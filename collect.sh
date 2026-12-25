#!/bin/bash
# Run on a host with one authorized Android device. No writes to the device.
set -eu
out=${1:-cache/device}
mkdir -p "$out"
adb get-state
adb shell 'for p in ro.build.version.release ro.build.version.sdk ro.vendor.build.version.sdk ro.product.first_api_level ro.product.cpu.abilist ro.vendor.product.cpu.abilist ro.vndk.version ro.treble.enabled ro.boot.slot_suffix ro.boot.dynamic_partitions; do echo "$p=$(getprop "$p")"; done
uname -rm
getenforce
cat /sys/fs/selinux/policyvers /vendor/etc/selinux/plat_sepolicy_vers.txt
ls -l /dev/block/by-name /dev/block/mapper /dev/*binder
ls /apex | grep vndk
service list
lshal' >"$out/probe.txt" 2>"$out/errors"
for p in vendor odm system system_ext product; do
 mkdir -p "$out/$p"
 adb pull "/$p/etc/vintf" "$out/$p/" 2>>"$out/errors" || echo "unavailable $p" >>"$out/errors"
done
