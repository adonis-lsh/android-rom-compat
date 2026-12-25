#!/bin/bash
set -euo pipefail
source ./env
source display/geometry.sh
echo "Screen ${w}x${h}"
bash display/build.sh
export PANEL_DIR=$(mktemp -d /dev/shm/panel.XXXXXX)
echo "Panel $PANEL_DIR"
python3 display/read.py "$PANEL_DIR" "$w" "$h" >"$PANEL_DIR/events" 2>&1 &
reader=$!
if [[ ${TOUCH_PANEL:-0} = 1 ]];then
 python3 display/touch.py "$PANEL_DIR" "$w" "$h" >"$PANEL_DIR/input" 2>&1 &
 touchpid=$!
 for i in {1..100};do test -S "$PANEL_DIR/wire" && break;sleep .1;done
fi
trap 'kill "$reader" ${touchpid:-} 2>/dev/null || true' EXIT
for i in {1..100};do test -S "$PANEL_DIR/panel" && break;sleep .1;done
test -S "$PANEL_DIR/panel"
AVD_ETHERNET=1 X10_OTA_POLICY=1 AVD_ENGINE=1 LIMIT=${LIMIT:-660} bash check-probe/run.sh "$1"
