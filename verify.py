from pathlib import Path
import hashlib
def require(name,*keys):
    s=Path('logs/'+name).read_text()
    for key in keys:
        if key not in s:raise RuntimeError((name,key))
    print('PASS',name)
require('vm',"Couldn't open /sys/fs/selinux/null")
require('selinux','servicemanager exit=255','Found 0 services','service list exit=0','Failed to read /vendor/etc/selinux/plat_sepolicy_vers.txt')
for n in (28,33):
    require('lab'+str(n),'metadata only: '+str(n)+'.0','Policy version must be between 15 and 31',"command 'recovery'")
require('lab28','kernel policyvers=33')
require('inventory','ro.build.version.sdk=28','elf audioserver lib ','elf surfaceflinger lib64 ')
if Path('cache/raw').exists():
    with open('cache/raw','rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
    require('images',h+'  cache/raw')
