#!/bin/bash
# Diskless control pair. Neither VM mounts Android partitions.
set -euo pipefail
source ./env
d=$(mktemp -d /dev/shm/dns.XXXXXX)
trap 'rm -r "$d"' EXIT
mkdir -p "$d/root"/{bin,proc,dev,sys}
cp cache/arm64/usr/bin/busybox "$d/root/bin/"
cat >"$d/root/init" <<'SH'
#!/bin/busybox sh
/bin/busybox --install -s /bin
export PATH=/bin
mount -t proc proc /proc
mount -t sysfs sysfs /sys
ip link set eth0 up
ip addr add 10.0.2.15/24 dev eth0
ip route add default via 10.0.2.2
echo BEGIN
for host in api.miwifi.com cdn.cnbj1.fds.api.mi-img.com;do
 for rr in A AAAA;do
  echo "query $rr $host"
  timeout 9 nslookup -type="$rr" "$host" 10.0.2.3
  echo "rc=$?"
 done
done
echo END
poweroff -f
SH
chmod 755 "$d/root/init"
(cd "$d/root" && find .|cpio --quiet -o -H newc) >"$d/ram"
for mode in on off;do
 echo "QEMU user networking restrict=$mode"
 timeout 60 qemu-system-aarch64 -M virt,gic-version=2 -accel tcg -cpu cortex-a57 -m 384 -smp 1 -display none -monitor none -nodefaults -serial stdio -no-reboot -kernel cache/goldfish/4.4.kernel -initrd "$d/ram" -append 'console=ttyAMA0 quiet panic=1' -netdev "user,id=lan,restrict=$mode" -device virtio-net-device,netdev=lan >"$d/result"
 tr -d '\r' <"$d/result" |sed -n '/^BEGIN$/,/^END$/p'
 grep -q '^END' "$d/result"
done
