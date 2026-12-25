import lzma,re,sys,subprocess,hashlib,pathlib,concurrent.futures
def fetch(a):
 p=d[a]; f='cache/'+a+'.deb'
 subprocess.run(['curl','--retry','2','-fsSL','https://deb.debian.org/debian/'+p['Filename'],'-o',f],check=True)
 h=hashlib.sha256(open(f,'rb').read()).hexdigest()
 assert h==p['SHA256']
 print(a,p['Version'],h,flush=True)
 subprocess.run(['dpkg-deb','-x',f,'cache/'+sys.argv[1]],check=True)
d={}
for s in lzma.open('cache/'+('arm' if sys.argv[1]=='arm64' else 'deb.debian.org'),'rt').read().split('\n\n'):
 if s.startswith('Package: '):
  n=s.split('\n',1)[0][9:]
  if n in sys.argv or n=='linux-image-arm64':d[n]=dict(re.findall('^([\\w-]+): (.*)',s,re.M))
if 'linux-image-arm64' in sys.argv:print(d['linux-image-arm64']['Depends'])
else:
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(fetch,sys.argv[2:]))
