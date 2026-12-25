#!/bin/bash
# Non-invasive checks for package scan and persisted installation on a virtual disk.
set -eu
source ./env
file=cache/goldfish/boot-cache.ext4
debugfs -c -R 'ls -p /system/package_cache/1' "$file" 2>/dev/null|awk -F/ '$2>0 && $6!="." && $6!=".."{n++} /MicoRomUpdate|MicoSettings|MicoLauncher/{print $6,$7} END{print "package cache entries",n+0}'
debugfs -c -R 'ls -p /system' "$file" 2>/dev/null|awk -F/ '/packages.xml|display-manager-state.xml/{print $6,$7}'
debugfs -c -R 'cat /system/packages.xml' "$file" 2>/dev/null|awk '/<package name="com.xiaomi.mico.romupdate"/ {print "MicoRomUpdate in packages.xml"}'
