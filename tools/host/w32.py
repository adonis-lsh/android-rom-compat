import gzip,hashlib,subprocess,re
for name in ('wine-devel-i386',):
 pkgs=[dict(re.findall('^([A-Za-z0-9-]+): (.*)',p,re.M)) for p in gzip.open('cache/wh32.gz','rt').read().split('\n\n') if p.startswith('Package: '+name+'\n')]
 d=next(p for p in pkgs if p['Version'].startswith('12.0~rc3'));print(name,d['Version'],d['Filename'],d['SHA256'],flush=True)
 f='cache/'+name+'.deb'
 subprocess.run(['curl','-fsSL','--retry','2','https://dl.winehq.org/wine-builds/debian/'+d['Filename'],'-o',f],check=True)
 assert hashlib.sha256(open(f,'rb').read()).hexdigest()==d['SHA256']
 subprocess.run(['dpkg-deb','-x',f,'cache/w11'],check=True)
