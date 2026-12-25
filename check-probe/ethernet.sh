#!/bin/bash
set -euo pipefail
log=logs/noir-avd-ethernet.txt
[[ ! -e $log ]]
status=0
AVD_ETHERNET=1 X10_OTA_POLICY=1 AVD_ENGINE=1 LIMIT=680 bash check-probe/run.sh "$1" >"$log" 2>&1 || status=$?
[[ $status = 124 ]] || exit 1
bash check-probe/report.sh "$log"
