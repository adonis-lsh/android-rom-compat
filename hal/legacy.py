from pathlib import Path
import re,subprocess as sp,concurrent.futures as cf,shutil,sys
sys.path.insert(0,'.')
from rom_hunt import fetch,base
lab=Path('cache/legacy-root/lab')
pie=Path('cache/tree/system')
def prepare(m):
 log=[]
 for arch,lib in [(32,'lib'),(64,'lib64')]:
  dest=lab/m/lib
  dest.mkdir(exist_ok=True,parents=True)
  main=next((base/m/lib/'hw').glob('*.so'))
  seen=set()
  todo=[main]
  while todo:
   p=todo.pop()
   if p.name in seen:continue
   seen.add(p.name)
   shutil.copyfile(p,dest/p.name)
   deps=re.findall(r'NEEDED.*?\[(.*?)\]',sp.check_output(['readelf','-Wd',p],text=True))
   for d in deps:
    if d in seen or any((pie/lib/x/d).is_file() for x in ['','vndk-28','vndk-sp-28']):continue
    assert re.fullmatch(r'[a-zA-Z0-9_@.+-]+\.so',d)
    s=fetch((m,lib+'/'+d))
    log.append(s)
    if (base/m/lib/d).is_file():todo.append(base/m/lib/d)
  with (lab/(m+str(arch))).open('w') as f:print(m,arch,lib,main.name,file=f)
 return log
with cf.ThreadPoolExecutor(4) as pool:
 with open('logs/legacy-fetch.txt','w') as f:
  for rows in pool.map(prepare,['A1','M40','09411','G11']):print(*rows,sep='\n',file=f)
