#!/bin/bash
# Only public OTA hostname, policy counts and certificate identity. No proxy URLs or headers.
set -euo pipefail
source ./env
python3 - <<'PY'
import json
a=json.load(open('/etc/codex/network-policy.json'))
print('startup HTTP policy',a['http_network_policy']['type'])
for k in ('domains','ip_ranges'):
 print('startup TCP entries',k,len(a['tcp_network_access'][k]))
PY
curl -sS --max-time 16 -I -o /dev/null -w 'proxy=%{proxy_used} connect=%{http_connect} status=%{http_code} verify=%{ssl_verify_result}\n%{certs}' https://api.miwifi.com/ |grep -E '^proxy=|^Issuer:|^Subject:'|sed -n '1,3p'
PYTHONPATH=cache/x10a/python python3 - <<'PY'
from pyaxmlparser import APK
a=APK('cache/x10a/update.apk')
app=a.get_android_manifest_xml().find('application')
print(a.package,'targetSdk',a.get_target_sdk_version(),'networkSecurityConfig',app.get('{http://schemas.android.com/apk/res/android}networkSecurityConfig'))
PY
