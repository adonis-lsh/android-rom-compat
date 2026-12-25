#!/bin/bash
# Read-only board dependency inventory, no interaction with security services.
set -euo pipefail
source ./env
for f in /bin/rpmb_svc /lib/libtz_uree.so /lib64/libtz_uree.so /bin/hw/android.hardware.keymaster@3.0-service /lib64/hw/android.hardware.keymaster@3.0-impl.so;do
 echo "$f"
 debugfs -R "cat $f" cache/x10a/vendor.img 2>/dev/null | strings | grep -E '^(lib[^ /]*\.so$|/dev/)'
done
grep -E 'CONFIG_(TEE|MMC|VIRTIO_BLK)( |=)' cache/goldfish/4.4.kernel.config
debugfs -R 'cat /init.rc' cache/x10a/system.img 2>/dev/null |grep -E 'kernel/sysrq |bootchart (start|stop)'
