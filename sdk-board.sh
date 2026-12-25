#!/bin/bash
# Only provision an unpersonalized, offline QEMU board. No imported userdata.
set -euo pipefail
source ./env
d=$1
[[ $d =~ ^/dev/shm/x10-board\.[a-zA-Z0-9]+$ ]]
img=$d/vendor.img
sdk=cache/sf/extract
grep -F 'Android/sdk_phone_arm64/generic_arm64:9/' "$sdk/build.prop"
for f in /bin/hw/android.hardware.keymaster@3.0-service /lib64/hw/android.hardware.keymaster@3.0-impl.so /lib64/libkeymaster3device.so;do
 sha256sum "$sdk$f"
 debugfs -R "ea_get -f $d/label $f security.selinux" "$img"
 meta=$(debugfs -R "stat $f" "$img" 2>/dev/null)
 mode=$(awk '/Mode:/{print $6;exit}' <<<"$meta")
 gid=$(awk '/^User:/{print $4;exit}' <<<"$meta")
 [[ $mode =~ ^0[0-7]{3}$ && $gid =~ ^[0-9]+$ ]]
 cat > "$d/commands" <<EOT
rm $f
write $sdk$f $f
set_inode_field $f mode 0100${mode:1}
set_inode_field $f gid $gid
ea_set -f $d/label $f security.selinux
EOT
 debugfs -w -f "$d/commands" "$img"
 debugfs -R "cat $f" "$img" 2>/dev/null |cmp - "$sdk$f"
 debugfs -R "ea_get -f /dev/stdout $f security.selinux" "$img" 2>/dev/null|cmp - "$d/label"
done
