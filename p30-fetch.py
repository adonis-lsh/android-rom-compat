"""Download pinned public references as data only."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp,hashlib,tarfile,io
base=Path("cache/p30")
base.mkdir(exist_ok=True,parents=True)
kernel='6bc4174363742645cd328e263d85584759c88254af28af97a981eedcb706f5d1'
user='1374e7fc5e90056000dacb11056d57eab6f0714e0d635b3f1dd3f57f4aade64e'
urls=[f'https://codeload.github.com/xb-557/p30-linux-build/tar.gz/{kernel}']+[f'https://raw.githubusercontent.com/xb-557/p30-mainline/{user}/'+p for p in ['device/root/usr/share/alsa/ucm2/conf.d/P30/HiFi.conf','device/root/usr/share/alsa/ucm2/conf.d/P30/P30.conf','docs/status.md','kernel/dts/ums9230-teclast-p30.dts']]
def fetch(u):
 data=sp.check_output(['curl','-fsSL','--max-time','45','--retry','2',u])
 if 'codeload' in u:
  with tarfile.open(fileobj=io.BytesIO(data)) as arc:
   for x in arc:
    if x.isfile() and x.name.endswith(('.dts','.config','.patch','/series','/base.rev')):
     (base/Path(x.name).name).write_bytes(arc.extractfile(x).read())
 else:(base/('user-'+Path(u).name)).write_bytes(data)
 return hashlib.sha256(data).hexdigest()+' '+u
with ThreadPoolExecutor(5) as pool:
 for line in pool.map(fetch,urls):print(line)
