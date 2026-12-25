#!/bin/bash
set -euo pipefail
if [ ! -f cache/bk.deb ]; then
 curl -fsSL https://deb.debian.org/debian/pool/main/l/linux-signed-arm64/linux-image-6.1.0-50-arm64_6.1.176-1_arm64.deb -o cache/bk.deb
fi
echo '914f75b57a8e165d85fb910c3e2dcc7000a05a9fea3f42f90b26e8dd590d5f06  cache/bk.deb' | sha256sum -c -
mkdir -p cache/bk
dpkg-deb --fsys-tarfile cache/bk.deb | tar -xC cache/bk --wildcards './boot/*' './lib/modules/*/kernel/*.ko'
