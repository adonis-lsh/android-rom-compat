#!/bin/bash
set -euo pipefail
source ./env
d=$(mktemp -d /dev/shm/width.XXXXXX)
trap 'rm -r "$d"' EXIT
debugfs -R "dump /system/priv-app/MiSystemUI/MiSystemUI.apk $d/ui.apk" cache/x10a/system.img
export LD_LIBRARY_PATH=$PWD/cache/apktools/usr/lib/x86_64-linux-gnu/android:$PWD/cache/amd64/usr/lib/7zip:$LD_LIBRARY_PATH
cache/apktools/usr/bin/aapt dump --values resources "$d/ui.apk" |
 awk '/^ +config /{cfg=$0} /^ +resource 0x7f070404 /{print cfg;print;getline;print}'
