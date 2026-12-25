#!/bin/bash
set -eu
source ./env
tools=$PWD/cache/apktools/usr
export LD_LIBRARY_PATH=$tools/lib/x86_64-linux-gnu/android:$PWD/cache/amd64/usr/lib/7zip:$LD_LIBRARY_PATH
d=$(mktemp -d /dev/shm/probe.XXXXXX)
trap 'rm -r "$d"' EXIT
debugfs -R "dump /system/framework/framework-res.apk $d/framework-res.apk" cache/x10a/system.img
manifest=check-probe/AndroidManifest.xml
src=check-probe/Boot.smali
apk=cache/check-probe.apk
if [[ ${SETTINGS_PROBE:-0} = 1 ]];then
 sed 's/lab.x10.check/lab.x10.settings/g' "$manifest" > "$d/AndroidManifest.xml"
 manifest=$d/AndroidManifest.xml
 sed 's|lab/x10/check/|lab/x10/settings/|g;s/com.xiaomi.mico.romupdate.CheckUpdateActivity/com.xiaomi.mico.settings.bigscreen.BigSettingActivity/g;s/"com.xiaomi.mico.romupdate"/"com.xiaomi.mico.settings"/g' "$src" > "$d/Boot.smali"
 src=$d/Boot.smali
 apk=cache/settings-probe.apk
 if [[ ${DEFER_SETTINGS:-0} = 1 ]];then
  sed -i 's/lab.x10.settings/lab.x10.later/' "$manifest"
  src=check-probe/Later.smali
  apk=cache/later-probe.apk
 fi
fi
"$tools/bin/aapt" package -M "$manifest" -I "$d/framework-res.apk" -F "$d/base.apk"
java -cp cache/x10a/lib/jadx-1.5.1-all.jar com.android.tools.smali.smali.Main assemble "$src" -o "$d/classes.dex"
(cd "$d";zip -q base.apk classes.dex)
keytool -genkeypair -keystore "$d/key" -storepass ephemeral -alias probe -dname CN=Lab -keyalg RSA -validity 30
signer(){ java -cp "$tools/share/java/*" com.android.apksigner.ApkSignerTool "$@"; }
signer sign --ks "$d/key" --ks-pass pass:ephemeral --out "$apk" "$d/base.apk"
signer verify --verbose "$apk"
