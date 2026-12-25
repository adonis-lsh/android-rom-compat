#!/bin/bash
# Only disposable AVD volumes, never personal data. No raw task extras or identifiers.
set -euo pipefail
source ./env
[[ $1 =~ ^/dev/shm/resume-[0-9]+\.ext4$ && ! -L $1 && -O $1 ]]
if [[ $(stat -c%h "$1") != 1 ]];then echo 'Live copy, provisional only';fi
tmp=$(mktemp /dev/shm/check-XXXXXX)
trap 'unlink "$tmp"' EXIT
cp --sparse=always "$1" "$tmp"
e2fsck -p "$tmp" || test $? = 1
readfs(){ debugfs -R "$1" "$tmp" 2>/dev/null; }
readfs 'cat /system/packages.xml' |grep -oE '<package name="(lab.x10.check|lab.x10.settings|lab.x10.later|com.xiaomi.mico.romupdate)"' || true
if readfs "stat /data/lab.x10.check/files/boot-received" |grep -q 'Type: regular';then echo 'BOOT_COMPLETED received';fi
for path in /data/lab.x10.check/files/startActivity-returned /user/0/lab.x10.check/files/startActivity-returned; do
 if readfs "stat $path" |grep -q 'Type: regular'; then echo 'startActivity returned'; break;fi
done
if readfs "stat /data/lab.x10.later/files/alarm-scheduled" |grep -q 'Type: regular';then echo "Settings alarm scheduled";fi
for marker in boot-received startActivity-returned;do
 if readfs "stat /data/lab.x10.settings/files/$marker" |grep -q 'Type: regular';then echo "Settings probe $marker";fi
done
for base in /system_ce/0/recent_tasks /system/recent_tasks;do
 for task in $(readfs "ls -p $base"|awk -F/ '$6 ~ /^[0-9]+_task.xml$/ {print $6}');do
  echo "$base/$task"
  readfs "cat $base/$task"|grep -oE '(real_activity|component)="[a-zA-Z0-9._/$]+"'|sort -u || true
 done
done
readfs 'ls -p /system/dropbox'|awk -F/ '$6 ~ /crash|watchdog|anr/ {split($6,a,"@");print a[1]}'|sort|uniq -c
for file in $(readfs 'ls -p /misc/update_engine_log'|awk -F/ '$6 ~ /^update_engine\.[a-zA-Z0-9_.-]+$/ {print $6}');do
 echo "Engine log $file"
 readfs "cat /misc/update_engine_log/$file"|grep -Ei 'boot.control|bootctrl|[Ss]lot|binder|daemon|service started|failed to initialize'|cut -c1-175|head -18 || true
done
base=/system/usagestats/0/daily
for file in $(readfs "ls -p $base"|awk -F/ '$6 ~ /^[0-9]+(-c)?$/ {print $6}');do
 readfs "cat $base/$file"|python3 -c '
import sys,xml.etree.ElementTree as ET
for event in ET.fromstring(sys.stdin.buffer.read()).iter("event"):
 if event.get("package") in ("com.xiaomi.mico.romupdate","com.xiaomi.mico.settings"):
  print("Usage event",event.get("class"),event.get("type"))'
done
# Read exclusively fixed lifecycle/status tokens. Never export raw app logs.
readfs 'cat /media/0/Android/data/com.xiaomi.mico.romupdate/files/log/MicoRomUpdate.log' |
 strings |grep -oE 'CheckUpdateActivity on(Create|Resume|Pause|Destroy|Stop|Start)|romUpdateServiceConnection.onServiceConnected|RomUpdateEngineCallback.onStatusUpdate, status = [0-9-]+|Network is not available|handleCheckUpdate|onProcessStartup|MSG_CHECK_UPDATE will be sent after [0-9]+ ms|MSG_[A-Z_]+|RomUpdateService: process startup|RemoteException|Network becomes available' || true
