#!/bin/bash
# Only a disposable copy is truncated. Never open the source for writing.
set -euo pipefail
source ./env
d=$(mktemp -d /dev/shm/x10-test.XXXXXX)
trap 'rm -r "$d"' EXIT
src=cache/x10a/payload.bin
sha256sum -c logs/x10-original-sha.txt
python3 verify-x10a.py "$src" >"$d/verify"
diff -u logs/x10-signature.txt "$d/verify"
echo "PASS baseline"
head -c 120000 "$src" >"$d/truncated.bin"
if python3 verify-x10a.py "$d/truncated.bin" >"$d/out" 2>&1;then exit 1;fi
grep -q 'unexpected file size' "$d/out"
echo "PASS incomplete file rejected"
