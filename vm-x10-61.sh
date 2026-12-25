#!/bin/bash
set -eu
source ./env
export QEMU_MODULE_DIR=$PWD/cache/amd64/usr/lib/x86_64-linux-gnu/qemu
gpu=()
seconds=190
if [ "${1:-}" = graphics ]; then seconds=155; gpu=(-device virtio-gpu-pci,xres=800,yres=1280); fi
case "${1:-st03}" in
 st03) vendor=cache/st03/vendor_a.img; fs=erofs;;
 x10a) vendor=cache/x10a/vendor.img; fs=ext4;;
 graphics) vendor=cache/x10a/graphics.img; fs=ext4;;
 *) exit 2;;
esac
d=cache/x10a/bkram-${1:-st03}
mkdir -p "$d"/{bin,dev,proc,sys,rom}
cp cache/arm64/usr/bin/busybox "$d/bin/"
for m in virtio_pci_modern_dev virtio_pci_legacy_dev virtio_pci virtio_mmio virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 binder_linux libcrc32c erofs failover net_failover virtio_net drm drm_kms_helper drm_shmem_helper virtio_dma_buf virtio-gpu; do
 cat "$(find cache/bk -name "$m.ko")" >"$d/$m.ko"
done
cat >"$d/init" <<'INIT'
#!/bin/busybox sh
/bin/busybox --install -s /bin
export PATH=/bin
mount -t devtmpfs devtmpfs /dev
mount -t proc proc /proc
mount -t sysfs sysfs /sys
for i in virtio_pci_modern_dev virtio_pci_legacy_dev virtio_pci virtio_mmio virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 libcrc32c erofs failover net_failover virtio_net; do insmod /$i.ko; done
if [ -f /enablegpu ]; then for i in drm drm_kms_helper drm_shmem_helper virtio_dma_buf virtio-gpu; do insmod /$i.ko; done; fi
mount -t ext4 -o ro,noload /dev/vda /rom || poweroff -f
mount -t VENDOR_FS -o ro /dev/vdb /rom/vendor || poweroff -f
for i in proc dev sys; do mount --bind /$i /rom/$i; done
grep -E 'ro.product.(device|model)=|ro.build.version.sdk=' /rom/system/build.prop
grep -E 'ro.vendor.build.fingerprint=|ro.board.platform=' /rom/vendor/build.prop
echo "vendor policy $(cat /rom/vendor/etc/selinux/plat_sepolicy_vers.txt)"
insmod /binder_linux.ko devices=binder,hwbinder,vndbinder
mount -t ext4 -o rw,nosuid,nodev /dev/vdc /rom/data || poweroff -f
grep /rom/data /proc/mounts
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
if [ "${1:-}" = graphics ]; then touch "$d/enablegpu"; fi
chmod +x "$d/init"
(cd "$d" && find . | cpio -o -H newc) >"$d.cpio"
data=$(mktemp cache/x10a/data.XXXXXX)
trap 'rm -f "$data"' EXIT
truncate -s 2G "$data"
MKE2FS_CONFIG=cache/amd64/etc/mke2fs.conf mkfs.ext4 -q -F -m 0 "$data"
timeout "$seconds" qemu-system-aarch64 -M virt -accel tcg -cpu cortex-a76 -m 2048 -smp 2 -display none -monitor none "${gpu[@]}" -netdev user,id=net0 -device virtio-net-pci,romfile=,netdev=net0 -nodefaults -serial stdio -no-reboot -kernel cache/bk/boot/vmlinuz-* -initrd "$d.cpio" -append 'console=ttyAMA0 loglevel=7 panic=1 security=selinux lsm=capability,selinux' -drive file=cache/x10a/system.img,format=raw,if=virtio,readonly=on -drive file="$vendor",format=raw,if=virtio,readonly=on -drive file="$data",format=raw,if=virtio
