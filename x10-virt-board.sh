#!/bin/bash
# Independent virtual board definition for an empty, disposable QEMU data disk.
set -eu
source ./env
d=cache/x10a
image=${LAB_IMAGE:-virtboard.img}
case "$image" in updatecheck.img|virtboard.img) ;; *) exit 2;; esac
cp --sparse=always "$d/ramdisplay.img" "$d/$image"
echo '/dev/block/vdc /data ext4 noatime,nosuid,nodev wait,check' > "$d/fstab.virtlab"
printf 'on fs\n    mount_all /vendor/etc/fstab.virtlab\n' >"$d/init.virtlab.rc"
if [ "$image" = updatecheck.img ]; then cat x10-check.rc >> "$d/init.virtlab.rc"; fi
printf 'u:object_r:vendor_configs_file:s0\0' > "$d/config.label"
for name in /etc/init/hw/init.virtlab.rc /etc/fstab.virtlab;do
 debugfs -w -R "write $d/${name##*/} $name" "$d/$image"
 debugfs -w -R "set_inode_field $name mode 0100644" "$d/$image"
 debugfs -w -R "ea_set -f $d/config.label $name security.selinux" "$d/$image"
done
