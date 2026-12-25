#!/bin/bash
# Count compiled app files in synthetic test volumes without reading app contents.
set -euo pipefail
source ./env
[[ $1 =~ ^/dev/shm/resume-[0-9]+\.ext4$ ]]
temp=$(mktemp /dev/shm/dex-progress-XXXXXX)
trap 'unlink "$temp"' EXIT
cp --sparse=always "$1" "$temp"
e2fsck -p "$temp" >/dev/null || test $? = 1
printf '%s ' "$(date -u +%T)"
for abi in arm arm64;do
 debugfs -R "ls -p /dalvik-cache/$abi" "$temp" 2>/dev/null |awk -F/ -v abi="$abi" '$6~/\.apk@classes\.(dex|vdex)$/ {count++;size+=$7} END{printf "%s files=%d bytes=%d ",abi,count,size}'
done
debugfs -R 'ls -p /system' "$temp" 2>/dev/null|awk -F/ '$6 && $6!="." && $6!=".."{n++}END{print "system entries=" n+0}'
