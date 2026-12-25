#!/bin/bash
set -eu
source ./env
tools=$PWD/cache/apktools/usr
export LD_LIBRARY_PATH=$tools/lib/x86_64-linux-gnu/android:$PWD/cache/amd64/usr/lib/7zip:$LD_LIBRARY_PATH
d=$(mktemp -d /dev/shm/probe.XXXXXX)
trap 'rm -r "$d"' EXIT
debugfs -R "dump /system/framework/framework-res.apk $d/framework-res.apk" cache/x10a/system.img
"$tools/bin/aapt" package -M check-probe/AndroidManifest.xml -I "$d/framework-res.apk" -F "$d/base.apk"
java -cp cache/x10a/lib/jadx-1.5.1-all.jar com.android.tools.smali.smali.Main assemble check-probe/Boot.smali -o "$d/classes.dex"
(cd "$d";zip -q base.apk classes.dex)
keytool -genkeypair -keystore "$d/key" -storepass ephemeral -alias probe -dname CN=Lab -keyalg RSA -validity 30
signer(){ java -cp "$tools/share/java/*" com.android.apksigner.ApkSignerTool "$@"; }
signer sign --ks "$d/key" --ks-pass pass:ephemeral --out cache/check-probe.apk "$d/base.apk"
signer verify --verbose cache/check-probe.apk
