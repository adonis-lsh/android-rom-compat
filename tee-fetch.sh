#!/bin/bash
# Additional dependencies for the QEMU secure-world experiment in this workspace.
set -euo pipefail
mkdir -p cache/tfa
cd cache/tfa
fetch() {
 if [[ ! -f $1 ]];then curl -fSL --retry 2 "https://deb.debian.org/debian/pool/main/$2" -o "$1.part";mv "$1.part" "$1";fi
 echo "$3  $1" | sha256sum -c -
}
fetch bin.deb b/binutils/binutils-aarch64-linux-gnu_2.44-3_amd64.deb 6e5a9be38121213dda42189a525db01aad4dc52194b577d7d73d659a5843ce6c
fetch src.xz a/arm-trusted-firmware/arm-trusted-firmware_2.12.1+dfsg.orig.tar.xz 332c08d71867b7f0dce0bce4cb2abd80f19cb3e0a2de6fe07245c111189d6fb7
fetch op.deb o/optee-os/optee-os_4.5.0-2_arm64.deb 0375179a97c0325842cbc310e6cedcfa74aff4422448cd7afd9c00db65b3a9ad
fetch q11.deb q/qemu/qemu-system-arm_11.1.4+ds-1~bpo13+2_amd64.deb 88d741ef70e84df1caa32f2b1ea5ee70cce46d4553f9be2cba9a0b511ded12c7
mkdir -p src out
test -f src/Makefile || tar -xf src.xz --strip-components=1 -C src
dpkg-deb -x bin.deb out
dpkg-deb -x op.deb out
dpkg-deb --fsys-tarfile q11.deb |tar -x -C out ./usr/bin/qemu-system-aarch64
