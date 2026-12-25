#!/bin/bash
# Recover only an expendable copy of a stopped lab's data disk.
set -euo pipefail
source ./env
[[ $1 = cache/goldfish/boot-cache.ext4 || $1 =~ ^cache/goldfish/resume-[0-9]+\.ext4$ && $(stat -c %h "$1") = 1 ]]
tmp=$(mktemp cache/goldfish/data.XXXXXXXX)
trap 'unlink "$tmp"' EXIT
cp --sparse=always "$1" "$tmp"
e2fsck -p "$tmp" || test "$?" = 1
for dir in system system/dropbox anr tombstones data/com.xiaomi.mico.romupdate;do
 printf '%s entries ' "$dir"
 debugfs -R "ls -p /$dir" "$tmp" 2>/dev/null |awk -F/ '$6 && $6!="." && $6!=".."{n++}END{print n+0}'
done
for file in /tombstones/tombstone_0{0..9} /anr/mtk_traces.txt;do
 printf "%s " "$file"
 debugfs -R "cat $file" "$tmp" 2>/dev/null |sha256sum
done
bash x10-tombstones.sh "$tmp"
if debugfs -R 'stat /bootchart/proc_ps.log' "$tmp" 2>/dev/null|grep '^Inode:';then
 debugfs -R 'cat /bootchart/proc_ps.log' "$tmp" 2>/dev/null|python3 lab-chart.py
fi
