#!/bin/bash
# Test-only Vendor copy. Do not use on hardware.
set -euo pipefail
source ./env
d=cache/x10a
img=$d/virtio.img
cp --sparse=always "$d/lab-performance.img" "$img"
read_file(){ debugfs -R "cat $1" "$img" 2>/dev/null; }
read_file /build.prop > "$d/virtio.prop"
printf '\n# No GL ES1 presentation surface on the offscreen board\ndebug.sf.nobootanimation=1\n' >> "$d/virtio.prop"
printf 'u:object_r:vendor_file:s0\0' >"$d/prop.label"
{
 for rc in vpud fuelgauged_init android.hardware.ir@2.0-service;do
  echo "rm /etc/init/$rc.rc"
 done
 for abi in lib lib64;do
  echo "rm /$abi/hw/audio.primary.mt8168.so"
  echo "rm /$abi/hw/audio.r_submix.mt8168.so"
 done
 echo 'rm /build.prop'
 echo "write $d/virtio.prop /build.prop"
 echo "set_inode_field /build.prop mode 0100644"
 echo "ea_set -f $d/prop.label /build.prop security.selinux"
} > "$d/virtio.cmd"
debugfs -w -f "$d/virtio.cmd" "$img"
read_file /build.prop |cmp "$d/virtio.prop" -
for abi in lib lib64;do
 read_file "/$abi/hw/audio.primary.default.so" |file -
done
read_file /etc/selinux/precompiled_sepolicy |sha256sum
# Fail on partial debugfs edits, which may otherwise return status 0.
while read -r command path; do
 if [[ $command = rm && $path != /build.prop ]]; then
  if debugfs -R "stat $path" "$img" 2>/dev/null |grep '^Inode:';then exit 1;fi
 fi
done < "$d/virtio.cmd"
for abi in lib lib64;do
 test "$(read_file "/$abi/hw/audio.primary.default.so" | python3 -c 'import sys;print(sys.stdin.buffer.read()[:4].hex())')" = '7f454c46'
done
cmp <(read_file /etc/selinux/precompiled_sepolicy) <(debugfs -R 'cat /etc/selinux/precompiled_sepolicy' "$d/vendor.img" 2>/dev/null)
