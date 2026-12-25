import json,subprocess,urllib.parse,concurrent.futures,hashlib,pathlib,base64
urls={'pie_matrix':'https://android.googlesource.com/platform/hardware/interfaces/+/android-9.0.0_r1/compatibility_matrices/compatibility_matrix.3.xml?format=TEXT','t_matrix':'https://android.googlesource.com/platform/hardware/interfaces/+/android-13.0.0_r1/compatibility_matrices/compatibility_matrix.7.xml?format=TEXT','vintf':'https://source.android.com/docs/core/architecture/vintf/match-rules','vndk':'https://source.android.com/docs/core/architecture/vndk','phh':'https://raw.githubusercontent.com/phhusson/device_phh_treble/android-9.0/base.mk','td':'https://raw.githubusercontent.com/TrebleDroid/device_phh_treble/android-13.0/base.mk','mi':'https://www.mi.com/service/mirom/','unixnu':'https://raw.githubusercontent.com/UniXNU/UniXNU/main/README.md'}
def get(k):
 u=urls[k];p=pathlib.Path('cache/'+k+'.ref')
 r=subprocess.run(['curl','-sSL','--max-time','35','-o',str(p),'-w','%{http_code}',u],capture_output=True)
 print(k,u,r.stdout,hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else '-',flush=True)
 if 'format=TEXT' in u and r.stdout==b'200':p.with_suffix('.xml').write_bytes(base64.b64decode(p.read_bytes()))
 if 'issues?' in u and r.stdout==b'200':
  for a in json.loads(p.read_bytes())['items'][:8]:print(k,a['html_url'],a['title'][:90])
for i,q in enumerate(['"X10A" 小米','"小米智能家庭屏"','"小爱" "OTA" 音箱','"X10A" xiaomi']):urls[str(i)]='https://api.github.com/search/issues?q='+urllib.parse.quote(q+' is:issue')
with concurrent.futures.ThreadPoolExecutor(7) as e:list(e.map(get,urls))
