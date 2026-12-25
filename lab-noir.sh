#!/bin/bash
# X10A QEMU board has no IR transmitter. Keep service, manifest and features consistent.
set -euo pipefail
source ./env
d=$(mktemp -d /dev/shm/x10-board.XXXXXX)
trap 'rm -f "$d"/{vendor.img,manifest.xml,label,commands,prop,proplabel}; rmdir "$d"' EXIT
img=$d/vendor.img
cp --sparse=always cache/x10a/virtio.img "$img"
p=/etc/vintf/manifest.xml
debugfs -R "cat $p" "$img" >"$d/manifest.xml"
python3 - "$d/manifest.xml" "${NO_SENSORS:-0}" <<'PY'
import sys,re,pathlib,xml.etree.ElementTree as ET
p=pathlib.Path(sys.argv[1])
s=p.read_bytes()
names={'android.hardware.ir'}
if sys.argv[2]=='1': names.add('android.hardware.sensors')
out=s
for name in sorted(names):
    pattern=rb'    <hal format="hidl">\s*<name>'+re.escape(name.encode())+rb'</name>.*?</hal>\s*?\n'
    out,n=re.subn(pattern,b'',out,flags=re.S)
    assert n==1
before=ET.fromstring(s)
after=ET.fromstring(out)
assert [ET.tostring(h) for h in before if h.findtext('name') not in names]==[ET.tostring(h) for h in after]
p.write_bytes(out)
PY
printf 'u:object_r:vendor_configs_file:s0\0' > "$d/label"
cat >"$d/commands" <<EOT
rm /etc/permissions/android.hardware.consumerir.xml
rm $p
write $d/manifest.xml $p
set_inode_field $p mode 0100644
ea_set -f $d/label $p security.selinux
EOT
if [[ ${NO_SENSORS:-0} = 1 ]];then
 cat >>"$d/commands" <<EOT
rm /etc/init/android.hardware.sensors@1.0-service-mediatek.rc
rm /etc/permissions/android.hardware.sensor.light.xml
rm /etc/permissions/android.hardware.sensor.proximity.xml
EOT
fi
if [[ ${NO_GROUPING:-0} = 1 ]];then
 debugfs -R 'cat /build.prop' "$img" 2>/dev/null |sed 's/^ro.vendor.mtk_bg_power_saving_support=1$/ro.vendor.mtk_bg_power_saving_support=0/' > "$d/prop"
 grep -qx 'ro.vendor.mtk_bg_power_saving_support=0' "$d/prop"
 printf '\npersist.vendor.alarmgroup=0\n' >> "$d/prop"
 printf 'u:object_r:vendor_file:s0\0' > "$d/proplabel"
 cat >>"$d/commands" <<EOT
rm /build.prop
write $d/prop /build.prop
set_inode_field /build.prop mode 0100644
ea_set -f $d/proplabel /build.prop security.selinux
EOT
fi
debugfs -w -f "$d/commands" "$img"
debugfs -R "cat $p" "$img" 2>/dev/null|cmp - "$d/manifest.xml"
export BOARD_NOIR="$img"
if [[ ${SDK_BOARD:-0} = 1 ]];then
 bash sdk-board.sh "$d"
 RESUME_LAB=0 KEEP_LAB=0 LIMIT=${LIMIT:-320} bash vm-gold.sh 4.4 noir
 exit $?
fi
RESUME_LAB=1 LIMIT=${LIMIT:-220} bash vm-gold.sh 4.4 noir
