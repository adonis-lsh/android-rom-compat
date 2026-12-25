#!/bin/bash
# Diskless ARM64 control: guest NAT DNS and HTTPS with original X10A trust roots.
set -euo pipefail
source ./env
d=$(mktemp -d /dev/shm/nattls.XXXXXX)
trap 'rm -r "$d"' EXIT
r=$d/root
mkdir -p "$r"/{bin,lib,proc,dev,sys,etc} cache/netprobe/cache
if [[ ! -e cache/netprobe/cache/arm64/usr/bin/openssl ]];then
 (cd cache/netprobe;ln -sf ../../arm cache/arm;python3 ../../fetch.py arm64 openssl libssl3t64 libc6 zlib1g libzstd1)
fi
usr=cache/netprobe/cache/arm64/usr
cp cache/arm64/usr/bin/busybox "$usr/bin/openssl" "$r/bin/"
cp -L "$usr"/lib/aarch64-linux-gnu/{ld-linux-aarch64.so.1,libc.so.6,libssl.so.3,libcrypto.so.3,libz.so.1,libzstd.so.1} "$r/lib/"
debugfs -R "rdump /system/etc/security/cacerts $d" cache/x10a/system.img 2>/dev/null
for c in "$d"/cacerts/*;do cat "$c";echo;done >"$r/roots.pem"
date +%s >"$r/epoch"
echo 'nameserver 10.0.2.3' >"$r/etc/resolv.conf"
cat >"$r/init" <<'SH'
#!/bin/busybox sh
/bin/busybox --install -s /bin
export PATH=/bin LD_LIBRARY_PATH=/lib
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t tmpfs tmpfs /dev
mdev -s
ip link set eth0 up
ip addr add 10.0.2.15/24 dev eth0
ip route add default via 10.0.2.2
echo BEGIN
date -u -s "@$(cat /epoch)"
openssl version
echo "X10A roots $(grep -c 'BEGIN CERTIFICATE' /roots.pem)"
host=api.miwifi.com
timeout 10 nslookup -type=A "$host" 10.0.2.3
printf 'HEAD / HTTP/1.1\r\nHost: %s\r\nConnection: close\r\n\r\n' "$host" | timeout 24 openssl s_client -4 -connect "$host:443" -servername "$host" -verify_hostname "$host" -verify_return_error -CAfile /roots.pem -no-CApath -no-CAstore -brief -ign_eof >/result 2>&1
echo "TLS probe rc=$?"
grep -Ei 'HTTP/|verify |error|connect|errno|verification|protocol version|subject=|issuer=|failed|not found' /result |head -15
echo END
poweroff -f
SH
chmod 755 "$r/init"
(cd "$r" && find .|cpio --quiet -o -H newc) >"$d/ram"
timeout 55 qemu-system-aarch64 -M virt,gic-version=2 -accel tcg -cpu cortex-a57 -m 384 -smp 1 -display none -monitor none -nodefaults -serial stdio -no-reboot -kernel cache/goldfish/4.4.kernel -initrd "$d/ram" -append 'console=ttyAMA0 quiet panic=1' -netdev user,id=lan,restrict=off -device virtio-net-device,netdev=lan -device virtio-rng-device >"$d/result"
tr -d '\r' <"$d/result" |sed -n '/^BEGIN$/,/^END$/p'
grep -q '^END' "$d/result"
