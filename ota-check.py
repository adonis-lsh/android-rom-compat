"""One anonymous read-only check. No serial number, credentials or device signature."""
import json, time, urllib.request, urllib.parse, urllib.error
from pathlib import Path

params = dict(model='x10a',version='2.11.3',channel='stable',locale='zh_CN',time=int(time.time()*1000))
url='https://api.miwifi.com/rs/grayupgrade/v2/x10a?'+urllib.parse.urlencode(params)
print('GET',url)
try:
    response=urllib.request.urlopen(url,timeout=30)
except urllib.error.HTTPError as exc:
    response=exc
except OSError as exc:
    raise SystemExit(str(exc))
with response:
    raw=response.read(2**20)
    print('HTTP',response.status,response.headers.get('Content-Type'),len(raw))
cache=Path('cache/latest')
cache.mkdir(exist_ok=True,parents=True)
(cache/'ota-response').write_bytes(raw)
try:
    obj=json.loads(raw)
except ValueError:
    raise SystemExit('No JSON update result')
print('code',obj.get('code'),'message',str(obj.get('message') or obj.get('msg'))[:180])
data=obj.get('data')
if not isinstance(data,dict):
    raise SystemExit('No update data. Latest version unknown.')
for key in ('currentInfo','upgradeInfo'):
    entry=data.get(key)
    if not isinstance(entry,dict):
        print(key,'absent')
        continue
    print(key,entry.get('toVersion'),entry.get('size'))
    link=urllib.parse.urlsplit(entry.get('link') or '')
    if link.hostname and link.hostname.endswith('.mi-img.com'):
        print(link.hostname,link.path)
