"""Read selected public firmware files only, with no execution or flashing."""
import hashlib, subprocess as sp,re,concurrent.futures as cf
from pathlib import Path
import xml.etree.ElementTree as X
base=Path('cache/hunt/roms')
sources={
'A1':('Hadenix/zte_p963f01d_dump','a0dde91d9801a05acb2e91b56f2bb8fa0ebb3f1d','sp9863a'),
'M40':('teclast/m40_eea','M40_EEA-user-10-QP1A.190711.020-35666-release-keys','ums512'),
'RMX3261':('Jiovanni-dump/realme_rmx3261_dump','2903fc9194f36a72e43140c173b9f9a35ebd7e3f','ums512'),
'G11':('nokia/sct_sprout','Shadowcat_Natv-user-11-RP1A.201005.001-29538-release-keys','ums9230'),
'G21':('nokia/scp_sprout','ShadowcatPlus_Natv-user-11-RP1A.201005.001-29538-release-keys','ums9230'),
'A03':('samsung/a03','a03nnxx-user-11-RP1A.200720.012-A035FXXU1AUL4-release-keys','ums9230'),
'RMX3511':('Dumpyard-Sarthak/realme_re549c_dump5679','c7db4068ffa7b30d1bdff01ccee90c4496c0ee8f','ums9230'),
'P682LPN':('RadGoodNow/okbuddygsi-dumps-itel-P682LPN','6f7f23711f32f94ca508fb6f12f94cb357ef67b9','ums9230'),
'S665L':('kAzusaa47dmp/itel_itel-s665l_dump','524a6754680b8e8e42a89bdad6b5059bcb23a79d','ums9230')}
for build in ['09411','38414','52215']:
 sources[build]=('sprd/ums512_1h10',f'ums512_1h10_Natv-user-10-QP1A.190711.020-{build}-release-keys','ums512')
def fetch(t):
 m,path=t
 repo,ref,soc=sources[m]
 if len(ref)==40:url=f'https://raw.githubusercontent.com/{repo}/{ref}/vendor/{path}'
 else:url=f'https://dumps.tadiphone.dev/dumps/{repo}/plain/vendor/{path}?h={ref}'
 f=base/m/path
 f.parent.mkdir(exist_ok=True,parents=True)
 if not f.exists():
  p=sp.run(['curl','-fsSL','--retry','1','--max-time','30',url],capture_output=True)
  if p.returncode:return f'ERROR {m} {path} {p.stderr.decode()[:90].strip()} {url}'
  b=p.stdout
  if not b or b'<html' in b[:400].lower() or (path.endswith('.so') and b[:4]!=b'\x7fELF'):return f'INVALID {m} {path} {url}'
  f.write_bytes(b)
 return f'{m} {hashlib.sha256(f.read_bytes()).hexdigest()} {f.stat().st_size} {url}'
tasks=[]
for m,(_,_,soc) in sources.items():
 for path in ['build.prop','etc/vintf/manifest.xml','etc/selinux/plat_sepolicy_vers.txt','etc/audio_hw.xml' if m=='A1' else 'etc/audio_pcm.xml',f'lib/hw/audio.primary.{soc}.so',f'lib64/hw/hwcomposer.{soc}.so']:
  tasks.append((m,path))
if __name__=="__main__":
 with cf.ThreadPoolExecutor(5) as pool:
  with open('logs/rom-fetch.txt','w') as log:
   for s in pool.map(fetch,tasks):print(s,file=log,flush=True)

def describe(label,folder):
 prop=dict(line.split('=',1) for line in (folder/'build.prop').read_text().splitlines() if '=' in line and not line.startswith('#'))
 root=X.parse(folder/'etc/vintf/manifest.xml').getroot()
 hal={x.findtext('name'):x.findtext('version') for x in root.findall('hal')}
 print(label,prop.get('ro.product.vendor.model'),prop.get('ro.board.platform'),prop.get('ro.vendor.build.version.sdk','Pie fingerprint' if label=='A1' else '?'),prop.get('ro.vendor.build.date'), 'FCM',root.get('target-level'),'audio/composer/mapper',*[hal.get('android.hardware.'+s) for s in ['audio','graphics.composer','graphics.mapper']])
 pcm=(folder/'etc/audio_pcm.xml') if label!='V39' else Path('cache/st03/odm/etc/audio_pcm.xml')
 if pcm.exists():
  for section in X.parse(pcm).getroot():
   for x in section.findall('mm_normal'):
    print('  ',section.tag,*[k+'='+str(x.get(k)) for k in ('card','device','channels','rate','period_size','period_count','format','FE_device')])
 else: print('  ',prop.get('ro.vendor.build.fingerprint'),(folder/'etc/audio_hw.xml').read_text().splitlines()[1])
if __name__=='__main__':
 for name in sources:describe(name,base/name)
 describe('V39',Path('cache/st03/vendor'))
