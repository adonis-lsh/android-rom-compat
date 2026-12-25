#!/bin/bash
# Offline evidence only. No device identities or network addresses.
set -euo pipefail
source ./env
d=$(mktemp -d /dev/shm/wlan.XXXXXX)
trap 'rm -r "$d"' EXIT
vendor_read(){ debugfs -R "$1" cache/x10a/vendor.img 2>/dev/null; }
echo 'X10A 2.11.3'
strings cache/x10a/dtbo.img |grep -E '^mediatek,mt7663[-_]wifi' |sort -u
vendor_read 'ls -p /lib/modules' |cut -d/ -f6|grep mt7663
vendor_read 'dump /lib/modules/wlan_drv_gen4_mt7663.ko '"$d/wifi.ko"
readelf -p .modinfo "$d/wifi.ko" |grep -E 'alias=|vermagic=|depends='
for path in /manifest.xml /etc/vintf/manifest.xml;do
 if vendor_read "stat $path"|grep -q 'Type: regular';then
  vendor_read "cat $path" |grep -F '<name>android.hardware.wifi</name>' -A6
 fi
done
echo 'MS-ST03 V39 candidate 6H10 Go'
grep 'compatible = "sprd,sc2355' cache/st03/board6.dts
grep 'insmod .*sprd_wlan_combo' cache/st03/odm/etc/init/wcn.rc|sort -u
readelf -p .modinfo cache/st03/vendor_dlkm/lib/modules/sprd_wlan_combo.ko |grep -E 'alias=.*sc2355|vermagic=|depends='
grep '^wifi.interface=' cache/st03/vendor/build.prop
grep -F '<name>android.hardware.wifi</name>' -A6 cache/st03/vendor/etc/vintf/manifest/android.hardware.wifi@1.0-service.xml
echo 'QEMU replay'
grep -o 'virtio-net-device,netdev=lan' vm-gold.sh
grep -F 'eth0: <' logs/noir-avd-replay.txt
grep -E 'Network becomes available|SSLHandshakeException|Trust anchor for certification path' logs/noir-avd-replay-delta.txt |sort|uniq -c
echo 'Stock updater network availability predicate'
grep -A3 'public static boolean isNetworkAvailable' cache/x10a/decoded/sources/com/xiaomi/mico/romupdate/Utils.java
