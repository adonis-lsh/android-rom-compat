#!/bin/bash
# Stock Android 9 SDK vendor with only virtual board configuration and display adaptations.
set -euo pipefail
source ./env
d=$(mktemp -d /dev/shm/x10-avd.XXXXXX)
cleanup() {
 for f in "$d"/audio_param/*.xml "$d"/egl32-*.so "$d"/{vendor.img,battery.cil,ota.cil,eth.xml,panel.rc,contexts,vendor_lab_panel_exec,vendor_app_file,dirlabel,dirlabel-lib,dirlabel-egl,features.xml,mtk-impl,mtk-intf,manifest.xml,prop,commands,config,rc,fstab,vendor_file,vendor_configs_file,same_process_hal_file,egl-list};do
  if [[ -f $f ]];then unlink "$f";fi
 done
 if [[ -d $d/audio_param ]];then rmdir "$d/audio_param";fi
 rmdir "$d"
}
trap cleanup EXIT
img=$d/vendor.img
cp --sparse=always cache/sf/vendor.ext4 "$img"
if [[ ${AVD_EGL32:-0} = 1 ]];then
 e2fsck -fp "$img" || test $? = 1
 resize2fs "$img" 192M
 python3 avd-egl32.py "$d" >"$d/egl-list"
fi
debugfs -R 'cat /build.prop'  "$img" >"$d/prop"
cat >>"$d/prop" <<'PROPS'

debug.sf.nobootanimation=1
persist.vendor.duraspeed.support=0
persist.vendor.duraspeed.app.on=0
persist.vendor.alarmgroup=0
ro.vendor.mtk_bg_power_saving_support=0
PROPS
if [[ ${SHOW_BOOTANIM:-0} = 1 && -n ${PANEL_DIR:-} ]];then
 sed -i 's/^debug.sf.nobootanimation=1$/debug.sf.nobootanimation=0/' "$d/prop"
fi
if [[ ${LOW_RAM_BOARD:-0} = 1 ]];then echo ro.config.low_ram=true >>"$d/prop";fi
if [[ ${LEGACY_HWUI:-0} = 1 ]];then echo debug.hwui.renderer=opengl >>"$d/prop";fi
if [[ ${AVD_LAZY_GL:-0} = 1 ]];then echo ro.zygote.disable_gl_preload=true >>"$d/prop";fi
if [[ ${AVD_AUDIO:-0} = 1 ]];then
 echo 'ro.hardware.gatekeeper=ranchu' >> "$d/prop"
 debugfs -R "rdump /etc/audio_param $d" cache/x10a/vendor.img
 test -s "$d/audio_param/AudioParamOptions.xml"
fi
echo '/dev/block/vdc /data ext4 noatime,nosuid,nodev wait,check' >"$d/fstab"
printf 'on fs\n    mount_all /vendor/etc/fstab.virtlab\n' >"$d/rc"
if [[ ${CHECK_PROBE:-0} != 1 ]];then sed '/^on boot/,$d' x10-check.rc >>"$d/rc";fi
if [[ ${AVD_ENGINE:-0} = 1 ]];then
 printf '\non boot\n    start update_engine\n' >>"$d/rc"
fi
add(){
 printf 'u:object_r:%s:s0\0' "$3" > "$d/$3"
 printf 'u:object_r:vendor_file:s0\0' >"$d/vendor_file"
 echo "write $1 $2"
 echo "set_inode_field $2 mode 0100644"
 echo "ea_set -f $d/$3 $2 security.selinux"
}
lab=cache/sf-swift-root/lab/lib64
{
 if [[ -d $d/audio_param ]];then
  echo 'mkdir /etc/audio_param'
  echo 'set_inode_field /etc/audio_param mode 040755'
  echo "ea_set -f $d/vendor_configs_file /etc/audio_param security.selinux"
  for f in "$d"/audio_param/*.xml;do add "$f" "/etc/audio_param/${f##*/}" vendor_configs_file;done
 fi
 if [[ ${AVD_MINIMAL:-0} = 1 ]];then
  python3 - "$d/manifest.xml" "${AVD_LIMITED:-0}" <<'PYTHON'
from pathlib import Path
from xml.etree import ElementTree as ET
import sys
t=ET.parse('cache/sf/extract/manifest.xml')
root=t.getroot()
targets=['android.hardware.sensors','android.hardware.camera.provider']
if sys.argv[2] in ('1','gnss'): targets.append('android.hardware.gnss')
if sys.argv[2]=='1': targets.append('android.hardware.media.omx')
for tag in targets:
    matches=[h for h in root.findall('hal') if h.findtext('name')==tag]
    assert len(matches)==1
    root.remove(matches[0])
t.write(sys.argv[1])
PYTHON
  if [[ ${AVD_LIMITED:-0} = 1 || ${AVD_LIMITED:-0} = gnss ]];then
   echo 'rm /etc/init/android.hardware.gnss@1.0-service.rc'
   if [[ $AVD_LIMITED = 1 ]];then echo 'rm /etc/init/android.hardware.media.omx@1.0-service.rc';fi
   core=/etc/permissions/handheld_core_hardware.xml
   sed -E '/<feature name="android.hardware.(location.gps|camera[^"]*|sensor[.][^"]*)"/d' "cache/sf/extract$core" >"$d/features.xml"
   # Offline framework-adapter test only. No RF controller or pairing support.
   if [[ ${BT_FRAMEWORK:-0} = 1 ]];then
    [[ ${SETTINGS_PROBE:-0} = 1 && ${OTA_TUNNEL:-0} = 0 ]]
    sed -i '/<\/permissions>/i\    <feature name="android.hardware.bluetooth"/>' "$d/features.xml"
    grep -q '<feature name="android.hardware.bluetooth"/>' "$d/features.xml"
   fi
   echo "rm $core"
   add "$d/features.xml" "$core" vendor_configs_file
  fi
  echo 'rm /manifest.xml'
  add "$d/manifest.xml" /manifest.xml vendor_configs_file
  echo 'rm /etc/init/android.hardware.sensors@1.0-service.rc'
  echo 'rm /etc/init/android.hardware.camera.provider@2.4-service_64.rc'
  for file in cache/sf/extract/etc/permissions/android.hardware.camera*.xml;do echo "rm /etc/permissions/${file##*/}";done
 fi
 if [[ ${MTK_AUDIO:-0} = 1 ]];then
  debugfs -R 'cat /lib64/hw/android.hardware.audio@4.0-impl-mediatek.so' cache/x10a/vendor.img >"$d/mtk-impl"
  debugfs -R 'cat /lib64/vendor.mediatek.hardware.audio@4.1.so' cache/x10a/vendor.img >"$d/mtk-intf"
  readelf -h "$d/mtk-impl" |grep -q AArch64
  readelf -h "$d/mtk-intf" |grep -q AArch64
  echo 'rm /lib64/hw/android.hardware.audio@4.0-impl.so'
  add "$d/mtk-impl" /lib64/hw/android.hardware.audio@4.0-impl-mediatek.so vendor_file
  add "$d/mtk-intf" /lib64/vendor.mediatek.hardware.audio@4.1.so vendor_file
 fi
 if [[ -f $d/egl-list ]];then
  for dir in /lib /lib/egl;do
   echo "mkdir $dir"
   echo "set_inode_field $dir mode 040755"
   debugfs -R "ea_get -f $d/dirlabel $dir security.selinux" cache/x10a/vendor.img 2>/dev/null
   cp "$d/dirlabel" "$d/dirlabel-${dir##*/}"
   echo "ea_set -f $d/dirlabel-${dir##*/} $dir security.selinux"
  done
  while read -r path label;do add "$d/egl32-${path##*/}" "/lib/$path" "$label";done <"$d/egl-list"
 fi
 if [[ ${GOLDFISH_POWER:-0} = 1 && ${POWER_LABEL:-0} = 1 ]];then
  # Match the SDK battery type to this board's physical MMIO address.
  # No permission rules or security attributes of other devices change.
  cil=/etc/selinux/vendor_sepolicy.cil
  cp "cache/sf/extract$cil" "$d/battery.cil"
  grep '^[(]genfscon sysfs /devices/platform/a040000.goldfish_battery/power_supply ' "cache/sf/extract$cil" |sed 's@/a040000.goldfish_battery/@/bf100000.battery/@' >>"$d/battery.cil"
  if [[ ${X10_OTA_POLICY:-0} = 1 ]];then
   # Retain only the exact OEM update-engine IPC entries for the original platform.
   [[ ${AVD_ENGINE:-0} = 1 && ${CHECK_PROBE:-0} = 1 ]]
   debugfs -R "cat $cil" cache/x10a/vendor.img |
    grep -Ex '\(allow (platform_app_28_0 update_engine_service_28_0 \(service_manager \(find\)\)|platform_app_28_0 update_engine_28_0 \(binder \((call|transfer)\)\)|update_engine_28_0 platform_app_28_0 \(binder \(call\)\))\)' > "$d/ota.cil"
   [[ $(sort -u "$d/ota.cil" |wc -l) = 4 ]]
   cat "$d/ota.cil" >&2
   cat "$d/ota.cil" >>"$d/battery.cil"
  fi
  if [[ ${TOUCH_PANEL:-0} = 1 ]];then
   [[ -n ${PANEL_DIR:-} && ${SETTINGS_PROBE:-0} = 1 ]]
   cat display/touch.cil >>"$d/battery.cil"
   cat display/touch.rc >>"$d/rc"
   if [[ ${LATE_TOUCH:-0} = 1 ]];then
    printf '    disabled\n\non property:sys.boot_completed=1\n    start vendor.lab-panel\n' >>"$d/rc"
   fi
   add cache/x10a/lab-panel /bin/lab-panel vendor_lab_panel_exec
   echo "set_inode_field /bin/lab-panel mode 0100755"
  fi
  echo "rm $cil"
  add "$d/battery.cil" "$cil" vendor_configs_file
 fi
 if [[ ${CHECK_PROBE:-0} = 1 ]];then
  apk=cache/check-probe.apk
  if [[ ${SETTINGS_PROBE:-0} = 1 ]];then apk=cache/settings-probe.apk;fi
  if [[ ${DEFER_SETTINGS:-0} = 1 ]];then
   [[ ${SETTINGS_PROBE:-0} = 1 && ${OTA_TUNNEL:-0} = 0 ]]
   apk=cache/later-probe.apk
  fi
  test -s "$apk"
  echo 'mkdir /app'
  echo 'set_inode_field /app mode 040755'
  add "$apk" /app/CheckProbe.apk vendor_app_file
  echo "ea_set -f $d/vendor_app_file /app security.selinux"
 fi
 if [[ ${AVD_ETHERNET:-0} = 1 ]];then
  printf '%s\n' '<permissions><feature name="android.hardware.ethernet"/></permissions>' >"$d/eth.xml"
  add "$d/eth.xml" /etc/permissions/android.hardware.ethernet.xml vendor_configs_file
 fi
 echo 'rm /build.prop'
 add "$d/prop" /build.prop vendor_file
 add "$d/rc" /etc/init/hw/init.virtlab.rc vendor_configs_file
 add "$d/fstab" /etc/fstab.virtlab vendor_configs_file
 for f in cache/sf/extract/lib64/egl/*.so;do echo "rm /lib64/egl/${f##*/}";done
 for f in "$lab"/egl/*.so;do add "$f" "/lib64/egl/${f##*/}" same_process_hal_file;done
 add "$lab/libGLESv1_CM_ss.so" /lib64/libGLESv1_CM_ss.so same_process_hal_file
 if [[ -n ${PANEL_DIR:-} ]];then
  cp cache/sf/extract/ueventd.rc "$d/panel.rc"
  echo '/dev/vport4p1 0200 system graphics' >>"$d/panel.rc"
  cp cache/sf/extract/etc/selinux/vendor_file_contexts "$d/contexts"
  echo '/dev/vport4p1 u:object_r:graphics_device:s0' >>"$d/contexts"
  if [[ ${TOUCH_PANEL:-0} = 1 ]];then
   echo '/dev/vport4p2 0600 system graphics' >>"$d/panel.rc"
   echo '/dev/vport4p2 u:object_r:vendor_lab_wire:s0' >>"$d/contexts"
   echo '/vendor/bin/lab-panel u:object_r:vendor_lab_panel_exec:s0' >>"$d/contexts"
  fi
  echo 'rm /ueventd.rc'
  echo 'rm /etc/selinux/vendor_file_contexts'
  add "$d/panel.rc" /ueventd.rc vendor_configs_file
  add "$d/contexts" /etc/selinux/vendor_file_contexts vendor_configs_file
  if [[ ${SWIFT32:-0} = 1 ]];then
   [[ ${AVD_EGL32:-0} = 1 && ${LINEAR_PANEL:-0} = 1 && ${OTA_TUNNEL:-0} = 0 ]]
   echo 'rm /lib/egl/libGLES_mali.so'
   echo 'mkdir /lib/hw'
   echo 'set_inode_field /lib/hw mode 040755'
   echo "ea_set -f $d/vendor_file /lib/hw security.selinux"
   add cache/x10a/linear32.so /lib/hw/gralloc.default.so same_process_hal_file
   for f in cache/gfx/egl32/lib{EGL,GLESv1_CM,GLESv2}_swiftshader.so;do
    test -s "$f"
    add "$f" "/lib/egl/${f##*/}" same_process_hal_file
   done
  fi
  if [[ ${LINEAR_PANEL:-0} = 1 ]];then
   echo 'rm /lib64/hw/gralloc.default.so'
   add cache/x10a/linear.so /lib64/hw/gralloc.default.so same_process_hal_file
  fi
  add cache/x10a/panel.so /lib64/hw/hwcomposer.default.so vendor_file
 else
  add cache/x10a/sink.so /lib64/hw/hwcomposer.default.so vendor_file
 fi
} > "$d/commands"
debugfs -w -f "$d/commands" "$img"
for f in /etc/selinux/precompiled_sepolicy /bin/hw/android.hardware.keymaster@3.0-service /lib64/hw/android.hardware.keymaster@3.0-impl.so;do
 debugfs -R "cat $f" "$img" 2>/dev/null |cmp - "cache/sf/extract$f"
done
BOARD_NOIR=$img SDK_BOARD=1 RESUME_LAB=0 KEEP_LAB=0 LIMIT=${LIMIT:-260} bash vm-gold.sh 4.4 noir
