#!/bin/bash
# Collect only from the stopped volume named by the QEMU serial log.
set -euo pipefail
source ./env
log=${1:?serial log}
[[ $log =~ ^logs/noir-avd-[a-z0-9-]+\.txt$ ]]
data=$(awk '/^Isolated AVD volume /{print $4}' "$log")
[[ $data =~ ^/dev/shm/resume-[0-9]+\.ext4$ && $(stat -c%h "$data") = 1 ]]
base=${log%.txt}
python3 check-probe/clean-serial.py "$log"
bash avd-diagnostics.sh "$data" >"$base-errors.txt"
bash check-probe/inspect.sh "$data" >"$base-inspect.txt"
sed -i 's/[[:space:]]*$//' "$log" "$base-errors.txt" "$base-inspect.txt"
python3 avd-status.py "$log" |tail -5
cat "$base-inspect.txt"
grep -E '^Process:|IUpdateEngine.bind|^Abort message:' "$base-errors.txt" |sort|uniq -c || true
