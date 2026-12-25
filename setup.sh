#!/bin/bash
# Clean workspace on Debian trixie amd64, with python3, curl, dpkg-deb, binutils, xz
set -euo pipefail
mkdir -p cache/tree
for arch in amd64 arm64; do
 index=deb.debian.org
 if [[ $arch == arm64 ]]; then index=arm; fi
 curl -fsSL "https://deb.debian.org/debian/dists/trixie/main/binary-$arch/Packages.xz" -o cache/$index
 if [[ $arch == arm64 ]]; then
   kernel=$(python3 fetch.py arm64 linux-image-arm64 | cut -d' ' -f1)
   python3 fetch.py arm64 "$kernel" busybox-static
 else
   python3 fetch.py amd64 $(awk '!/^(busybox-static|linux-image-)/{print $1}' logs/packages)
 fi
done
source ./env
curl -fLsS https://github.com/phhusson/treble_experimentations/releases/download/v123/system-arm64-ab-vanilla-nosu.img.xz -o cache/pie.xz
grep ' cache/pie.xz$' logs/images | sha256sum -c -
xz -dk cache/pie.xz
simg2img cache/pie cache/raw
grep -E ' cache/(pie|raw)$' logs/images | sha256sum -c -
debugfs -R 'rdump /system cache/tree' cache/raw 2>cache/rd.err
python3 refs.py
python3 inspect_rom.py cache/tree/system cache/{pie,t}_matrix.xml >cache/inventory
