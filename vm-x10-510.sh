#!/bin/bash
set -eu
source ./env
export QEMU_MODULE_DIR=$PWD/cache/amd64/usr/lib/x86_64-linux-gnu/qemu
gpu=()
seconds=${SECONDS_LIMIT:-155}
board=''
case "${1:-x10a}" in
 x10a) vendor=cache/x10a/vendor.img; fs=ext4;;
 ram) vendor=cache/x10a/ramdisplay.img; fs=ext4;;
 board) board=androidboot.hardware=virtlab; vendor=cache/x10a/virtboard.img; fs=ext4;;
 check) board=androidboot.hardware=virtlab; vendor=cache/x10a/updatecheck.img; fs=ext4;;
 *) exit 2;;
esac
d=cache/x10a/bullram-${1:-x10a}
mkdir -p "$d"/{bin,dev,proc,sys,rom}
cp cache/arm64/usr/bin/busybox "$d/bin/"
for m in virtio virtio_ring virtio_pci virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 binder_linux ashmem_linux failover net_failover virtio_net; do
 cat "$(find cache/bull -name "$m.ko")" >"$d/$m.ko"
done
cat >"$d/init" <<'INIT'
#!/bin/busybox sh
/bin/busybox --install -s /bin
export PATH=/bin
mount -t devtmpfs devtmpfs /dev
mount -t proc proc /proc
mount -t sysfs sysfs /sys
for i in virtio virtio_ring virtio_pci virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 ashmem_linux failover net_failover virtio_net; do insmod /$i.ko; done
mount -t ext4 -o ro,noload /dev/vda /rom || poweroff -f
mount -t VENDOR_FS -o ro /dev/vdb /rom/vendor || poweroff -f
for i in proc dev sys; do mount --bind /$i /rom/$i; done
grep -E 'ro.product.(device|model)=|ro.build.version.sdk=' /rom/system/build.prop
grep -E 'ro.vendor.build.fingerprint=|ro.board.platform=' /rom/vendor/build.prop
echo "vendor policy $(cat /rom/vendor/etc/selinux/plat_sepolicy_vers.txt)"
insmod /binder_linux.ko devices=binder,hwbinder,vndbinder
mount -t ext4 -o rw,nosuid,nodev /dev/vdc /rom/data || poweroff -f
grep /rom/data /proc/mounts
ls -l /dev/ashmem /dev/binder
cat /proc/cgroups
ip link set eth0 up
ip addr add 10.0.2.15/24 dev eth0
ip route add default via 10.0.2.2
ip link show
for i in proc dev sys; do umount /rom/$i; done
echo '=== Android PID 1 ==='
exec switch_root /rom /init
INIT
sed -i "s/VENDOR_FS/$fs/" "$d/init"
if [[ ${1:-} == board || ${1:-} == check ]]; then
 python3 x10-net.py "$d" >"$d/net-modules"
 sed -i '/^mount -t ext4 -o rw/d; /^grep \/rom\/data/d; /^ip link set/i for mod in $(cat /net-modules); do insmod /$mod.ko; done' "$d/init"
fi
chmod +x "$d/init"
(cd "$d" && find . | cpio -o -H newc) >"$d.cpio"
data=$(mktemp cache/x10a/data.XXXXXX)
finish_disk() {
 if [[ $vendor == *updatecheck.img ]]; then
  debugfs -R "cat /local/tmp/virt-boot.txt" "$data" 2>/dev/null | grep -E "FATAL EXCEPTION|Start proc.*romupdate|Start.*CheckUpdateActivity|SystemServer:|SurfaceFlinger:|Zygote:" |cut -c1-180 >cache/x10a/virt-boot.txt || true
 fi
 if [ -f "$data" ]; then unlink "$data"; fi
}
trap finish_disk EXIT
truncate -s 2G "$data"
MKE2FS_CONFIG=cache/amd64/etc/mke2fs.conf mkfs.ext4 -O ^orphan_file -q -F -m 0 "$data"
timeout "$seconds" qemu-system-aarch64 -M virt -accel tcg,thread=multi -cpu cortex-a76 -m 2048 -smp 2 -display none -monitor none "${gpu[@]}" -netdev user,id=net0 -device virtio-net-pci,romfile=,netdev=net0 -nodefaults -serial stdio -no-reboot -kernel cache/bull/boot/vmlinuz-* -initrd "$d.cpio" -append "$board console=ttyAMA0 loglevel=7 panic=1 security=selinux lsm=capability,selinux" -drive file=cache/x10a/system.img,format=raw,if=virtio,readonly=on -drive file="$vendor",format=raw,if=virtio,readonly=on -drive file="$data",format=raw,if=virtio
