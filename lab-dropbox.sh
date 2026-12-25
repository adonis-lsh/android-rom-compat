#!/bin/bash
# Only Android synthetic guest system_server errors and top symbolic frames.
set -euo pipefail
source ./env
[[ $1 =~ ^(cache/goldfish|/dev/shm)/(data\.[a-zA-Z0-9]+|resume-[0-9]+\.ext4)$ ]]
temp=$(mktemp /dev/shm/x10-inspect-XXXXXX)
trap 'unlink "$temp"' EXIT
cp --sparse=always "$1" "$temp"
e2fsck -p "$temp" || test $? = 1
debugfs -R 'ls -p /system' "$temp" 2>/dev/null |awk -F/ '$6 && $6!="." && $6!=".."{print $6}'|sort|paste -sd' '
debugfs -R 'ls -p /system/dropbox' "$temp" 2>/dev/null|cut -d/ -f6 |sed -nE '/^(system_server_(wtf|crash|watchdog)|system_app_(crash|anr|native_crash))@[0-9]+\.txt(\.gz)?$/p' |while read -r file;do
 echo "$file"
 if [[ $file = *.gz ]] && ! (debugfs -R "cat /system/dropbox/$file" "$temp" 2>/dev/null | gzip -t 2>/dev/null);then
  echo "Unreadable gzip record skipped"
  continue
 fi
 debugfs -R "cat /system/dropbox/$file" "$temp" 2>/dev/null | { if [[ $file = *.gz ]];then gzip -dc;else cat;fi; }| awk '/^(Process:|[a-zA-Z0-9_.]+(Exception|Error|Failure|TerribleFailure)|android.util.Log\$TerribleFailure|Caused by:|Subject:|[[:space:]]*at (android\.|com\.android\.|com\.mediatek\.))/{if(n++<7 || /Caused by:|TerribleFailure|Exception:|Error:/)print substr($0,1,180)}'
done
