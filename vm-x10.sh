#!/bin/bash
set -eu
source ./env
case "${1:-st03}" in
 st03) vendor=cache/st03/vendor_a.img; fs=erofs;;
 x10a) vendor=cache/x10a/vendor.img; fs=ext4;;
 *) exit 2;;
esac
d=cache/x10a/ram
mkdir -p "$d"/{bin,dev,proc,sys,rom}
cp cache/arm64/usr/bin/busybox "$d/bin/"
for m in virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 binder_linux libcrc32c erofs; do
 xzcat "$(find cache/arm64 -name "$m.ko.xz")" >"$d/$m.ko"
done
cat >"$d/init" <<'INIT'
#!/bin/busybox sh
/bin/busybox --install -s /bin
export PATH=/bin
mount -t devtmpfs devtmpfs /dev
mount -t proc proc /proc
mount -t sysfs sysfs /sys
for i in virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 libcrc32c erofs; do insmod /$i.ko; done
mount -t ext4 -o ro,noload /dev/vda /rom || poweroff -f
mount -t VENDOR_FS -o ro /dev/vdb /rom/vendor || poweroff -f
for i in proc dev sys; do mount --bind /$i /rom/$i; done
grep -E 'ro.product.(device|model)=|ro.build.version.sdk=' /rom/system/build.prop
grep -E 'ro.vendor.build.fingerprint=|ro.board.platform=' /rom/vendor/build.prop
echo "vendor policy $(cat /rom/vendor/etc/selinux/plat_sepolicy_vers.txt)"
chroot /rom /system/bin/toybox uname -m
echo "toybox exit=$?"
insmod /binder_linux.ko devices=binder,hwbinder,vndbinder
chroot /rom /system/bin/servicemanager &
manager=$!
sleep 2
timeout 5 chroot /rom /system/bin/service list
echo "service list exit=$?"
kill $manager
wait $manager
for i in proc dev sys; do umount /rom/$i; done
echo '=== Android PID 1 ==='
exec switch_root /rom /init
INIT
sed -i "s/VENDOR_FS/$fs/" "$d/init"
chmod +x "$d/init"
(cd "$d" && find . | cpio -o -H newc) >cache/x10a/initrd
timeout 50 qemu-system-aarch64 -M virt -accel tcg -cpu cortex-a76 -m 2048 -smp 2 -nographic -monitor none -nic none -nodefaults -serial stdio -no-reboot -kernel cache/arm64/boot/vmlinuz-* -initrd cache/x10a/initrd -append 'console=ttyAMA0 loglevel=7 panic=1 security=selinux lsm=capability,selinux' -drive file=cache/x10a/system.img,format=raw,if=virtio,readonly=on -drive file="$vendor",format=raw,if=virtio,readonly=on
