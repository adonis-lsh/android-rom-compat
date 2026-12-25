#!/bin/bash
set -euo pipefail
source ./env
[[ ${LAB_CPUS:-2} =~ ^[24]$ ]] || exit 2
ver=${1:-4.4}
if [[ ${2:-} = noir ]]; then : "${BOARD_NOIR:?use lab-noir.sh}";fi
vendor=cache/x10a/updatecheck.img
if [[ ${2:-} = noir ]];then vendor=$BOARD_NOIR;fi
if [[ ${2:-} = virtio ]]; then vendor=cache/x10a/virtio.img;fi
if [[ ${2:-} = lab ]]; then vendor=cache/x10a/lab-performance.img;fi
case "$ver" in
 4.4) branch=android10-release; digest=a33bf992fc303b97e9033e1da75d89a0da15a11fa9e17a07ff4f6d21ae7d92e8;;
 4.14) branch=android11-release; digest=bf470d9ffecf50cdd114ebb6d5dc4a82e5b21593cf328900efcb4ce8d70dfe9f;;
 *) exit 2;;
esac
d=cache/goldfish/$ver
mkdir -p "$d"/{bin,dev,sys,proc,rom}
if ! test -s "$d.kernel"; then
 curl -fsSL "https://android.googlesource.com/platform/prebuilts/qemu-kernel/+/refs/heads/$branch/arm64/$ver/kernel-qemu2?format=TEXT" |base64 -d >"$d.kernel"
fi
echo "$digest  $d.kernel"|sha256sum -c -
cp cache/arm64/usr/bin/busybox "$d/bin/"
cat >"$d/init" <<'INIT'
#!/bin/busybox sh
/bin/busybox --install -s /bin
export PATH=/bin
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t tmpfs tmpfs /dev
mdev -s
ls -l /dev/vport* /sys/class/virtio-ports/* 2>/dev/null || true
for supply in /sys/class/power_supply/*;do readlink -f "$supply";done
for file in /sys/class/power_supply/*/uevent;do if test -r "$file";then cat "$file";fi;done
date -u -s "@$(cat /epoch)" || poweroff -f
echo "Virtual UTC: $(date -u)"
if [ -e /clocktest ]; then poweroff -f; fi
for d in vda vdb vdc;do echo "$d $(cat /sys/block/$d/size)";done
ls -l /dev/vd* /dev/ashmem /dev/*binder
test "$(cat /sys/block/vdc/size)" = 3072000 || poweroff -f
sysdev=vda; vendev=vdb
if [ "$(cat /sys/block/vdb/size)" = 6291456 ]; then sysdev=vdb; vendev=vda; fi
mount -t ext4 -o ro,noload /dev/$sysdev /rom || poweroff -f
mount -t ext4 -o ro,noload /dev/$vendev /rom/vendor || poweroff -f
grep ro.product.model /rom/system/build.prop
ip link set eth0 up
ip addr add 10.0.2.15/24 dev eth0
ip route add default via 10.0.2.2
ip link show
if grep -qw lab_nat_probe=1 /proc/cmdline; then
 # QEMU user-mode NAT DNS, before Android takes over the same NIC.
 for host in api.miwifi.com cdn.cnbj1.fds.api.mi-img.com;do
  echo "DNS begin $host"
  timeout 12 nslookup "$host" 10.0.2.3
  echo "DNS result $host rc=$?"
 done
fi
umount /dev
umount /sys
umount /proc
exec switch_root /rom /init
INIT
date -u +%s > "$d/epoch"
if [ "${2:-}" = clock ]; then touch "$d/clocktest"; elif [ -e "$d/clocktest" ]; then unlink "$d/clocktest"; fi
chmod +x "$d/init"
(cd "$d" && find .|cpio -o -H newc) > "$d.cpio"
scratch=cache/goldfish
if [[ ${BOARD_NOIR:-} = /dev/shm/x10-avd.* ]];then scratch=/dev/shm;fi
data=$(mktemp "$scratch/data.XXXXXX")
run_name=${2:-base}
if [[ ${SDK_BOARD:-0} = 1 ]];then run_name+=-sdk;fi
if [[ ${NO_GROUPING:-0} = 1 ]];then run_name+=-alarm;fi
if [[ ${NO_SENSORS:-0} = 1 ]];then run_name+=-nosensors;fi
if [[ ${TASK_REPORT:-0} = 1 ]]; then run_name+=-tasks; fi
finish_lab() {
 if [[ $scratch = /dev/shm ]];then unlink "$data";return;fi
 bash x10-tombstones.sh "$data" >"logs/x10-$ver-$run_name-${RESUME_LAB:-0}-stacks.txt" || true
 unlink "$data"
}
trap finish_lab EXIT
if [[ -n ${AVD_RESTART:-} ]];then
 [[ $scratch = /dev/shm && ${SDK_BOARD:-0} = 1 && ${RESUME_LAB:-0} = 0 && ${KEEP_LAB:-0} = 0 ]]
 [[ $AVD_RESTART =~ ^/dev/shm/resume-[0-9]+\.ext4$ && ! -L $AVD_RESTART && -O $AVD_RESTART ]]
 [[ $(stat -c %h "$AVD_RESTART") = 1 && $(stat -c %s "$AVD_RESTART") = 1572864000 ]]
 echo "Restart isolated lab from $AVD_RESTART"
 cp --sparse=always "$AVD_RESTART" "$data"
 e2fsck -p "$data" || [ "$?" = 1 ]
elif [ "${RESUME_LAB:-0}" = 1 ]; then
 [[ ${2:-} = lab || ${2:-} = noir || ${2:-} = virtio ]]
 cp --sparse=always cache/goldfish/boot-cache.ext4 "$data"
 e2fsck -p "$data" || [ "$?" = 1 ]
else
 truncate -s 1500M "$data"
 MKE2FS_CONFIG=cache/amd64/etc/mke2fs.conf mkfs.ext4 -O ^orphan_file,^metadata_csum_seed -q -F -m 0 "$data"
fi
if [[ ${BOOTCHART:-0} = 1 ]]; then
 [[ ${RESUME_LAB:-0} = 1 ]]
 run_name+=-chart
 debugfs -w -R 'write /dev/null /bootchart/enabled' "$data"
 debugfs -R 'stat /bootchart/enabled' "$data" 2>/dev/null | grep 'Type: regular'
fi
if [ "${KEEP_LAB:-0}" = 1 ]; then ln "$data" cache/goldfish/boot-cache.ext4; fi
if [ "${RESUME_LAB:-0}" = 1 ]; then ln "$data" cache/goldfish/resume-$$.ext4; fi
serial=stdio
if [[ ${TASK_REPORT:-0} = 1 ]]; then serial=mon:stdio; fi
diag=""
if [[ ${IPC_EVENTS:-0} = 1 ]];then diag="binder.debug_mask=512";fi
lan=user,id=lan
if [[ ${SDK_BOARD:-0} = 1 ]];then
 [[ ${RESUME_LAB:-0} = 0 && ${KEEP_LAB:-0} = 0 ]]
 if [[ ${LAB_NAT:-0} = 1 ]];then
  [[ ${OTA_TUNNEL:-0} = 0 && ${TOUCH_PANEL:-0} = 0 && ${CHECK_PROBE:-0} = 1 && ${AVD_ETHERNET:-0} = 1 && $scratch = /dev/shm ]]
  lan+=,restrict=off
  diag+=" lab_nat_probe=1"
  echo "QEMU user NAT restrict=off, no guestfwd or hostfwd"
 else
  lan+=,restrict=on
 fi
 if [[ ${OTA_TUNNEL:-0} = 1 ]];then
  [[ ${AVD_ETHERNET:-0} = 1 && -n ${AVD_RESTART:-} && $scratch = /dev/shm && $PWD =~ ^/[a-zA-Z0-9_./-]+$ ]]
  bash check-probe/ethernet-proxy.sh "$data"
  lan+=",guestfwd=tcp:10.0.2.100:8080-cmd:python3 $PWD/check-probe/ota-tunnel.py"
 fi
 ln "$data" "$scratch/resume-$$.ext4"
 echo "Isolated AVD volume $scratch/resume-$$.ext4 ($data)"
fi
if [[ ${AVD_SLOT_A:-0} = 1 ]];then
 [[ ${SDK_BOARD:-0} = 1 && $scratch = /dev/shm ]]
 # Select the single read-only system/vendor pair as slot a. No inactive slot.
 diag+=" androidboot.slot_suffix=_a"
fi
hardware=()
if [[ ${GOLDFISH_POWER:-0} = 1 ]];then
 [[ $ver = 4.4 && $scratch = /dev/shm ]]
 power=$d-power-$$
 bash goldfish-power.sh "$power"
 diag+=" mem=2032M"
 hardware=(-dtb "$power.dtb" -device "loader,file=$power.bin,addr=0xbf100000,force-raw=on")
fi
if [[ -n ${PANEL_DIR:-} ]];then
 [[ ${SDK_BOARD:-0} = 1 && $PANEL_DIR =~ ^/dev/shm/panel[.][A-Za-z0-9]+$ && -S $PANEL_DIR/panel ]]
 hardware+=(-device virtio-serial-device -chardev "socket,id=panel,path=$PANEL_DIR/panel" -device virtserialport,nr=1,chardev=panel,name=lab.display)
 if [[ ${TOUCH_PANEL:-0} = 1 ]];then
  [[ -S $PANEL_DIR/wire && ${OTA_TUNNEL:-0} = 0 ]]
  hardware+=(-chardev "socket,id=touch,path=$PANEL_DIR/wire" -device virtserialport,nr=2,chardev=touch,name=lab.touch)
 fi
fi
echo "Virtual CPUs ${LAB_CPUS:-2}"
timeout "${LIMIT:-225}" qemu-system-aarch64 -M virt,gic-version=2 -accel tcg,thread=multi -cpu cortex-a57 -m 2048 -smp "${LAB_CPUS:-2}" -display none -monitor none -nodefaults -serial "$serial" -no-reboot "${hardware[@]}" -kernel "$d.kernel" -initrd "$d.cpio" -append "console=ttyAMA0 loglevel=7 panic=1 androidboot.hardware=virtlab security=selinux $diag" -drive file="$data",format=raw,if=none,id=usr -device virtio-blk-device,drive=usr -drive file=cache/x10a/system.img,format=raw,if=none,id=sys,readonly=on -device virtio-blk-device,drive=sys -drive file="$vendor",format=raw,if=none,id=ven,readonly=on -device virtio-blk-device,drive=ven -netdev "$lan" -device virtio-net-device,netdev=lan
