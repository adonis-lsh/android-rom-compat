#!/bin/bash
set -euo pipefail
source ./env
d=cache/x10a
img=$d/lab-performance.img
cp --sparse=always "$d/updatecheck.img" "$img"
debugfs -R 'cat /build.prop' "$img" >"$d/board.prop"
sed -E 's/^(persist.vendor.duraspeed.(support|app.on))=1$/\1=0/' "$d/board.prop" >"$d/performance.prop"
test "$(grep -c '^persist.vendor.duraspeed.*=0$' "$d/performance.prop")" = 2
printf 'u:object_r:vendor_file:s0\0' >"$d/prop.label"
debugfs -w -R 'rm /build.prop' "$img"
debugfs -w -R "write $d/performance.prop /build.prop" "$img"
debugfs -w -R 'set_inode_field /build.prop mode 0100644' "$img"
debugfs -w -R "ea_set -f $d/prop.label /build.prop security.selinux" "$img"
debugfs -R 'cat /build.prop' "$img" |cmp "$d/performance.prop" -
grep '^persist.vendor.duraspeed' "$d/performance.prop"
