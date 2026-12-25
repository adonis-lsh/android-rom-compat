#!/usr/bin/env bash
# Run from repository root with unrar, erofs-utils, binutils and Python 3.
set -euo pipefail
rar=$(realpath "${1:?RAR path}")
unrar=$(command -v unrar-nonfree || command -v unrar)
mkdir -p cache/st03 logs
(
cd cache/st03
test "$(stat -c%s "$rar")" = 1799734947
echo "805ed30756aef8dd70cded1d6e439f0046d5895a3f71df35ca90afb8f15ee523  $rar" | sha256sum -c -
if test ! -e super.img; then
  "$unrar" p -inul "$rar" '*super_v39_st03.img' > super.img.partial
  mv super.img.partial super.img
fi
echo 'd31d78add2b2c09412077b417d74b6de107c823bc2cbdd207a0d9d933d80ff72  super.img' | sha256sum -c -
if test ! -e vendor_a.img; then
 python3 ../../super_parts.py super.img vendor_a odm_a vendor_dlkm_a system_dlkm_a > ../../logs/st03-layout.txt
fi
tail -n +2 ../../logs/st03-sha256.txt | sha256sum -c -
for p in vendor odm vendor_dlkm system_dlkm; do
 if test ! -d "$p"; then
   fsck.erofs --no-preserve --extract="$p.partial" "${p}_a.img"
   mv "$p.partial" "$p"
 fi
done
)
for p in vendor odm; do python3 vendor-report.py cache/st03/$p > logs/st03-$p.txt; done
if test -f cache/tree/system/build.prop; then python3 compare_st03.py > logs/st03-vs-pie.txt; fi
