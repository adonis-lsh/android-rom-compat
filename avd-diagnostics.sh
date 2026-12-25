#!/bin/bash
# Read only the disposable virtual board after shutdown. Do not export user data.
set -euo pipefail
source ./env
[[ $1 =~ ^(/dev/shm|cache/goldfish)/resume-[0-9]+\.ext4$ && $(stat -c%h "$1") = 1 ]]
bash lab-dropbox.sh "$1"
temp=$(mktemp /dev/shm/x10-stacks-XXXXXX)
trap 'unlink "$temp"' EXIT
cp --sparse=always "$1" "$temp"
e2fsck -p "$temp" || test $? = 1
for file in $(debugfs -R "ls -p /tombstones" "$temp" 2>/dev/null |awk -F/ '$6 ~ /^(tombstone_|\.temporary)[0-9]+$/ && $7+0>0 {print $6}');do
 debugfs -R "cat /tombstones/$file" "$temp" 2>/dev/null |
 awk '/^pid: /{if (++threads>1)exit;print substr($0,1,170)} /^signal |^Abort message: |^    #0[0-6] pc /{print substr($0,1,180)}' || true
done
debugfs -R 'cat /system/packages.xml' "$temp" 2>/dev/null |grep -c '<package name="com.xiaomi.mico.romupdate"' |sed 's/^/Registered updater count /' || true
