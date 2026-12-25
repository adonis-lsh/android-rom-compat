#!/usr/bin/env bash
set -euo pipefail
for partition in system vendor; do
    img=cache/cdn/x08a.$partition.img
    file=/build.prop
    if [ "$partition" = system ]; then file=/system/build.prop; fi
    echo "$img $file"
    debugfs -R "cat $file" "$img" | grep -E '^ro\.(product\.(cpu\.abilist.*|device|model|vendor.device)|build.version.(sdk|release)|build.fingerprint|vendor.build.fingerprint|board.platform|vndk.version|treble.enabled|zygote)='
done
debugfs -R 'cat /etc/vintf/manifest.xml' "$img" | grep -E '<manifest |<name>(vendor\.|.*(audio|graphics))'
for d in app priv-app lib; do
    echo "/system/$d"
    debugfs -R "ls -p /system/$d" cache/cdn/x08a.system.img | grep -iE 'mico|xiaomi|xiaoai|miot|launcher|/vndk'
done
