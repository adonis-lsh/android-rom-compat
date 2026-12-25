#!/bin/bash
# Inspect the genuine X10A Settings entry point, without changing package contents.
set -euo pipefail
source ./env
d=$(mktemp -d /dev/shm/settings.XXXXXX)
trap 'rm -r "$d"' EXIT
debugfs -R "dump /system/priv-app/MicoSettings/MicoSettings.apk $d/settings.apk" cache/x10a/system.img
sha256sum "$d/settings.apk" |cut -d' ' -f1
PYTHONPATH=cache/x10a/python python3 - "$d/settings.apk" <<'PY'
from pyaxmlparser import APK
import sys
apk=APK(sys.argv[1])
print(apk.package,apk.version_name)
for item in apk.get_android_manifest_xml().iter('activity'):
 if 'BigSettingActivity' in str(item.attrib):
  print(item.attrib,[list(a.attrib.values()) for a in item.iter('action')])
PY
bash cache/x10a/bin/jadx -j 2 --no-res --single-class com.xiaomi.mico.settings.bigscreen.fragment.BigSettingUpdateRomFragment --single-class-output "$d/Fragment.java" "$d/settings.apk" >"$d/jadx"
grep -nE 'void onResume|com.xiaomi.mico.romupdate.action.CHECK_UPDATE|setPackage\("com.xiaomi.mico.romupdate"|sendBroadcast\(intent\)' "$d/Fragment.java"
