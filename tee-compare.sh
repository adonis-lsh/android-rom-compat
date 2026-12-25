#!/bin/bash
set -euo pipefail
source ./env
echo 'MS-ST03 stock DT and vendor declarations'
grep -E 'compatible = "sprd,trusty' cache/st03/base.dts
grep -h '^service ' cache/st03/vendor/etc/init/{storageproxyd_android_vrpmb,rpmbserver_vrpmb,android.hardware.security.keymint@2.0-unisoc.service.trusty}.rc
echo 'X10A vendor dependencies'
bash lab-storage.sh |sed '/CONFIG_VIRTIO_BLK/,$d'
echo 'QEMU 11 lab'
cache/tfa/out/usr/bin/qemu-system-aarch64 -version | head -1
for cfg in cache/goldfish/4.4.kernel.config cache/bull/boot/config-* cache/arm64/boot/config-*;do
 echo "$cfg"
 grep -E '^(# )?CONFIG_(TEE|OPTEE|MMC|NETFILTER_XT_MATCH_QTAGUID|NETFILTER_XT_MATCH_QUOTA2|NETFILTER_XT_MATCH_QUOTA)(=| )' "$cfg"
done
