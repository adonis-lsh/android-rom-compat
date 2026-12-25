#!/bin/bash
set -euo pipefail
if [ ! -f cache/bull.deb ]; then
 curl -fsSL https://deb.debian.org/debian/pool/main/l/linux-signed-arm64/linux-image-5.10.0-32-arm64_5.10.223-1_arm64.deb -o cache/bull.deb
fi
echo '53850b52e93158e3055c1d18a5527f9f95250f44b16ee48fb5ab0b42bed44665  cache/bull.deb' | sha256sum -c -
mkdir -p cache/bull
dpkg-deb --fsys-tarfile cache/bull.deb | tar -xC cache/bull --wildcards './boot/*' './lib/modules/*/kernel/*.ko'
