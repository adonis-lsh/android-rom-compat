#!/bin/bash
set -euo pipefail
source ./env
d=cache/x10a
lab=cache/sf-swift-root/lab/lib64
test -f "$lab/hw/hwcomposer.default.so"
test -f "$lab/egl/libEGL_swiftshader.so"
cp --sparse=always "$d/vendor.img" "$d/graphics.img"
install_lib() {
 local from=$1 to=$2 label=$3
 printf 'u:object_r:%s:s0\0' "$label" >"$d/sectx"
 echo "rm $to"
 echo "write $from $to"
 echo "set_inode_field $to mode 0100644"
 echo "ea_set -f $d/$label $to security.selinux"
 cp "$d/sectx" "$d/$label"
}
{
 echo "rm /lib64/egl/libGLES_mali.so"
 for f in "$lab"/egl/*.so;do install_lib "$f" "/lib64/egl/${f##*/}" same_process_hal_file; done
 install_lib "$lab/libGLESv1_CM_ss.so" /lib64/libGLESv1_CM_ss.so same_process_hal_file
 install_lib "$lab/hw/hwcomposer.default.so" /lib64/hw/hwcomposer.mt8168.so vendor_file
 install_lib "$lab/hw/gralloc.default.so" /lib64/hw/gralloc.mt8168.so same_process_hal_file
 install_lib "$lab/hw/gralloc.default.so" /lib64/hw/gralloc.default.so same_process_hal_file
 install_lib cache/st03/vendor/lib64/libdrm.so /lib64/libdrm.so same_process_hal_file
} >"$d/graphics.cmd"
debugfs -w -f "$d/graphics.cmd" "$d/graphics.img" >"$d/graphics.log" 2>&1
debugfs -R 'ea_list /lib64/egl/libEGL_swiftshader.so' "$d/graphics.img"
for file in "$lab"/egl/*.so;do
 debugfs -R "cat /lib64/egl/${file##*/}" "$d/graphics.img" |cmp "$file" -
done
