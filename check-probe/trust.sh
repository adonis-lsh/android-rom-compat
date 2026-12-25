#!/bin/bash
# Read-only host comparison. Never import a CA, disable verification or pass a device ID.
set -eu
source ./env
d=$(mktemp -d /dev/shm/x10trust.XXXXXX)
trap 'rm -r "$d"' EXIT
mkdir "$d/empty"
debugfs -R "rdump /system/etc/security/cacerts $d" cache/x10a/system.img 2>/dev/null
for cert in "$d"/cacerts/*;do cat "$cert";echo;done >"$d/roots"
echo "X10A roots: $(grep -c 'BEGIN CERTIFICATE' "$d/roots")"
test -s "$d/roots"
for set in host X10A;do
 opts=()
 if [[ $set = X10A ]];then opts=(--cacert "$d/roots" --capath "$d/empty");fi
 echo "$set"
 rc=0
 curl -sS --head --max-time 16 --output /dev/null --write-out 'HTTP %{http_code} TLS verify %{ssl_verify_result}\n' "${opts[@]}" https://api.miwifi.com/ || rc=$?
 echo "exit $rc"
done
