#!/bin/bash
# Run on a stopped synthetic Ethernet volume that retains the same lab APK signature.
set -euo pipefail
log=logs/noir-avd-replay.txt
[[ ! -e $log ]]
rc=0
OTA_TUNNEL=1 AVD_ETHERNET=1 X10_OTA_POLICY=1 AVD_ENGINE=1 LIMIT=${LIMIT:-960} bash check-probe/run.sh "$1" >"$log" 2>&1 || rc=$?
[[ $rc = 124 ]] || exit 1
bash check-probe/report.sh "$log"
data=$(awk '/^Isolated AVD volume /{print $4}' "$log")
python3 check-probe/delta.py "$1" "$data" >"${log%.txt}-delta.txt"
