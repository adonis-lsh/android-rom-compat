#!/bin/bash
# Verify stock trust through the existing managed proxy. No update request or install.
set -euo pipefail
t=$(mktemp /dev/shm/routecheck.XXXXXX)
trap 'unlink "$t"' EXIT
PROXY_CONTROL=1 OEM_ONLY=1 bash check-probe/nat-https.sh | tee "$t"
grep -q '^Path: managed HTTPS proxy via guestfwd' "$t"
grep -qx 'X10A roots 137' "$t"
[[ $(grep -c '^CA bundle:' "$t") == 1 ]]
grep -qx 'CA bundle: /roots.pem' "$t"
if grep -qx 'TLS probe rc=0' "$t" && grep -qx 'Verification: OK' "$t" && grep -Eq '^HTTP/[0-9.]+ [1-5][0-9]{2}' "$t";then
 echo 'PASS stock TLS and HTTP exchange only; OTA eligibility unknown'
else
 echo 'FAIL stock TLS or HTTP exchange; no update requested'
 exit 1
fi
