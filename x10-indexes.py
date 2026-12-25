"""Read public firmware lists from GitHub, including forks missing from code search."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, subprocess, hashlib, re

out=Path("cache/trace")
out.mkdir(parents=True,exist_ok=True)
def fetch(url):
    dest=out/hashlib.sha256(url.encode()).hexdigest()
    if not dest.exists():
        data=subprocess.check_output(['curl','-fsSL','--max-time','18',url])
        dest.write_bytes(data)
    return dest.read_bytes()
def read(item):
    repo,branch,path=item
    url=f'https://raw.githubusercontent.com/{repo}/{branch}/{path}'
    try:
        data=fetch(url)
    except subprocess.CalledProcessError:
        return url,'FAILED',[]
    return url,hashlib.sha256(data).hexdigest(),[line[:180] for line in data.decode(errors='replace').splitlines() if re.search('x10a|家庭屏|0a62c',line,re.I)]
jobs=[]
for repo,path in [('duhow/xiaoai-patch','research/updates.md'),('azwhikaru/OpenMico_php','data/firmwares.json')]:
    jobs.append((repo,'HEAD',path))
    for f in json.loads(fetch('https://api.github.com/repos/'+repo+'/forks?per_page=100')):
        jobs.append((f['full_name'],f['default_branch'],path))
with ThreadPoolExecutor(5) as pool:
    records=list(pool.map(read,jobs))
for record in records: print(*record)
ok=[r for r in records if r[1]!='FAILED']
print('lists',len(records),'read',len(ok),'unique',len(set(r[1] for r in ok)),'matches',sum(bool(r[2]) for r in ok))
