#!/bin/bash
# Read-only, approximate progress from a disposable ext4 image. No app content.
set -eu
source ./env
case "$1" in cache/goldfish/data.*) ;; *) exit 2;; esac
while [ -f "$1" ];do
  date -u +%FT%TZ
  for dir in /system /user_de/0 /system/dropbox /tombstones /data /resource-cache /dalvik-cache/arm64 /system/package_cache;do
    debugfs -c -R "ls -p $dir" "$1" 2>/dev/null |awk -F/ -v dir="$dir" '$2>0 && $6!="." && $6!=".." {n++; if($6=="packages.xml" || $6=="display-manager-state.xml" || $6=="com.xiaomi.mico.romupdate") print "seen",$6}END{print dir,n+0}'
  done
  sleep 15
done
