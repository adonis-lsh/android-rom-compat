#!/bin/bash
set -euo pipefail
source ./env
d=cache/tfa
mode=${1:-linux}
if [[ ${NETWORK_MODULES:-0} = 1 && $mode = android ]]; then tag=android-net;else tag=$mode;fi
r=$d/ram-$tag
extra=()
kernel=(cache/arm64/boot/vmlinuz-*)
limit=18
if [[ $mode = android ]];then
 kernel=(cache/bull/boot/vmlinuz-*)
 limit=${LIMIT:-160}
 data=$(mktemp "$d/data.XXXXXX")
 trap 'unlink "$data"' EXIT
 cp --sparse=always cache/goldfish/boot-cache.ext4 "$data"
 e2fsck -p "$data" || test $? = 1
 extra=(-drive file=cache/x10a/system.img,format=raw,if=virtio,readonly=on -drive file=cache/x10a/virtio.img,format=raw,if=virtio,readonly=on -drive file="$data",format=raw,if=virtio -netdev user,id=net0 -device virtio-net-pci,romfile=,netdev=net0)
else
 [[ $mode = linux ]]
fi
mkdir -p "$r"/{bin,dev,sys,proc,rom}
cp cache/arm64/usr/bin/busybox "$r/bin/"
clang-19 --target=aarch64-linux-gnu -I/usr/include/x86_64-linux-gnu -fuse-ld=lld-19 -ffreestanding -nostdlib -static -O2 tee-version.c -o "$r/tee-version"
if [[ $mode = android ]];then
 for m in cqhci sdhci sdhci-pci tee optee virtio virtio_ring virtio_pci virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 ashmem_linux failover net_failover virtio_net binder_linux;do
  cp "$(find cache/bull -name "$m.ko")" "$r/"
 done
 if [[ $tag = android-net ]];then python3 x10-net.py "$r" > "$r/network.list";fi
else
for m in cqhci sdhci sdhci-pci tee optee;do
 xzcat "$(find cache/arm64 -name "$m.ko.xz")" > "$r/$m.ko"
done
fi
cat > "$r/init" <<'INIT'
#!/bin/busybox sh
/bin/busybox --install -s /bin
export PATH=/bin
mount -t devtmpfs devtmpfs /dev
mount -t proc proc /proc
mount -t sysfs sysfs /sys
for m in cqhci sdhci sdhci-pci tee optee;do insmod /$m.ko && echo "loaded $m";done
sleep 3
cat /proc/partitions
for f in /dev/mmcblk0 /dev/mmcblk0rpmb /dev/block/mmcblk0rpmb /dev/tee0 /dev/teepriv0 /dev/trustzone /dev/tzmem;do
 if test -e "$f"; then ls -l "$f";else echo "absent $f";fi
done
cat /sys/block/mmcblk0/device/type
/tee-version
case $? in
 0) echo 'TEE_IOC_VERSION OP-TEE OK; TEE_IOC_SHM_ALLOC 4096 OK';;
 2) echo 'TEE_IOC_VERSION OP-TEE OK; TEE_IOC_SHM_ALLOC failed';;
 *) echo 'TEE probe failed';;
esac
dd if=/dev/mmcblk0 bs=512 count=1 of=/tmp-sector && echo 'MMC media read OK'
INIT
if [[ $mode = android ]];then cat tee-android.init >>"$r/init";else echo 'poweroff -f' >>"$r/init";fi
chmod +x "$r/init"
(cd "$r" && find .|cpio -o -H newc) >"$d/initrd-$tag"
card=sd-card;size=512M;exe=qemu-system-aarch64
if [[ ${CARD:-emmc} = emmc ]]; then
 card=emmc,rpmb-partition-size=4194304;size=516M;exe=$d/out/usr/bin/qemu-system-aarch64
fi
media=$(mktemp "$d/disk.XXXXXX")
trap 'unlink "$media";if [[ -n ${data:-} ]];then unlink "$data";fi' EXIT
truncate -s "$size" "$media"
q=("$exe" -cpu cortex-a57 -smp 2 -m 2048 -display none -nodefaults -serial stdio -serial file:$d/secure-$tag.log -no-reboot -bios "$d/flash.bin" -drive file="$media",format=raw,if=none,id=em,snapshot=on -device sdhci-pci,id=sd -device "$card",drive=em "${extra[@]}")
mach=virt,secure=on,gic-version=3
"${q[@]}" -machine "$mach,dumpdtb=$d/virt-$tag.dtb"
# Linux 5.10 scans disabled memory nodes too. Keep secure RAM outside the normal allocator.
if [[ $mode = android ]];then fdtput -d "$d/virt-$tag.dtb" /secram@e000000 device_type; fi
fdtput -t s "$d/virt-$tag.dtb" /chosen bootargs 'androidboot.hardware=virtlab console=ttyAMA0 earlycon=pl011,0x9000000 panic=1 security=selinux lsm=capability,selinux'
fdtput -t x "$d/virt-$tag.dtb" /chosen linux,initrd-start 0 48000000
fdtput -t x "$d/virt-$tag.dtb" /chosen linux,initrd-end 0 "$(printf '%x' $((0x48000000+$(stat -c%s "$d/initrd-$tag"))))"
timeout "$limit" "${q[@]}" -machine "$mach" -dtb "$d/virt-$tag.dtb" -device loader,file="${kernel[0]}",addr=0x44000000,force-raw=on -device loader,file="$d/initrd-$tag",addr=0x48000000,force-raw=on
