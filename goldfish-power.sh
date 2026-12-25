#!/bin/bash
# QEMU virt, 2 GiB. Static virtual AC + battery register page for the stock Linux driver.
# See android-goldfish-4.4-dev/drivers/power/goldfish_battery.c. No dynamic interrupts.
set -euo pipefail
source ./env
p=$1
qemu-system-aarch64 -M "virt,gic-version=2,dumpdtb=$p.dtb" -cpu cortex-a57 -m 2048 -smp "${LAB_CPUS:-2}" -display none -nodefaults -monitor none -serial stdio
node=/battery@bf100000
fdtput -c "$p.dtb" "$node"
fdtput -t s "$p.dtb" "$node" compatible google,goldfish-battery
fdtput -t x "$p.dtb" "$node" reg 0 bf100000 0 1000
fdtput -t i "$p.dtb" "$node" interrupts 0 92 4
python3 - "$p.bin" <<'PY'
import struct,sys
# IRQ pending, enable, AC, charging, good, present, %, uV, deci-C, uAh, max uV, max uA
open(sys.argv[1],'wb').write(struct.pack('<12I',0,0,1,1,1,1,80,4100000,250,240000,5000000,1000000))
PY
