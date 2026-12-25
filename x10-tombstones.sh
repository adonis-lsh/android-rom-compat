#!/bin/bash
# Only keep process and top symbolic frames for the disposable emulator.
set -eu
source ./env
image=$1
case "$image" in cache/goldfish/data.*) ;; *) exit 2;; esac
for file in tombstone_0{0..9} .temporary{0..9};do
 debugfs -R "cat /tombstones/$file" "$image" 2>/dev/null |grep -aE '^(pid:|signal [0-9]+| +#[01][0-9] pc)'|head -22|cut -c1-215 || true
done
