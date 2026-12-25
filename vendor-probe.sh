#!/system/bin/sh
# Run via adb shell sh < vendor-probe.sh > ms-st03.txt
# No root, no writes on the device, no account or serial properties.
echo '[runtime]'
for p in ro.vendor.build.version.release ro.vendor.build.version.sdk ro.vendor.build.version.security_patch ro.vendor.api_level ro.board.api_level ro.board.first_api_level ro.product.first_api_level ro.vndk.version ro.vendor.vndk.version ro.treble.enabled ro.vendor.product.cpu.abilist ro.product.cpu.abilist ro.product.cpu.abilist32 ro.product.vendor.device ro.board.platform ro.hardware ro.boot.dynamic_partitions ro.build.ab_update ro.boot.slot_suffix ro.build.system_root_image; do
    echo "$p=$(getprop "$p")"
done
echo '[vendor file]'
grep -E '^ro\.(vendor\.build\.version\.(sdk|release|security_patch)|vndk\.version|vendor\.vndk\.version|board\.first_api_level|product\.first_api_level|vendor\.product\.cpu\.abilist)=' /vendor/build.prop
echo '[kernel]'
uname -rm
getenforce
for f in /vendor/etc/selinux/plat_sepolicy_vers.txt /sys/fs/selinux/policyvers; do
    echo "$f"
    cat "$f"
    echo
done
echo '[VINTF]'
for f in /vendor/etc/vintf/manifest.xml /vendor/manifest.xml /odm/etc/vintf/manifest.xml; do
    if [ -r "$f" ]; then
        echo "$f"
        sed -n '/<manifest[ >]/,/<\/manifest>/p' "$f" | head -n 5
        grep -E 'target-level|android.hardware.(audio|graphics|health|camera|power)' "$f"
    fi
done
echo '[services]'
service list | grep -E 'android.hardware.(audio|graphics|health|camera|power)'
lshal | grep -E 'android.hardware.(audio|graphics|health|camera|power)'
echo '[partitions]'
ls /dev/block/by-name /dev/block/mapper
echo '[VNDK]'
ls /apex | grep vndk
