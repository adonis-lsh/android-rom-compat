"""Collect original 32-bit EGL vendor dependencies for the temporary AVD."""
import subprocess,sys,re,tempfile
from pathlib import Path
if len(sys.argv)==1:
    tmp=tempfile.TemporaryDirectory(prefix='x10-avd.',dir='/dev/shm')
    d=Path(tmp.name)
else:
    d=Path(sys.argv[1])
assert d.parent==Path('/dev/shm') and d.name.startswith('x10-avd.')
def read(cmd):
    return subprocess.check_output(['debugfs','-R',cmd,'cache/x10a/vendor.img'],stderr=subprocess.DEVNULL)
libs=set(x.split('/')[5] for x in read('ls -p /lib').decode().splitlines() if x.count('/')>6)
stack=['egl/libGLES_mali.so']
seen=set()
while stack:
    f=stack.pop()
    if f in seen:continue
    assert re.fullmatch(r'(egl/)?[a-zA-Z0-9_.@+-]+\.so',f)
    label=read('ea_get -f /dev/stdout /lib/'+f+' security.selinux').rstrip(b'\0').decode()
    if label not in ['u:object_r:same_process_hal_file:s0','u:object_r:vendor_file:s0']:
        raise ValueError((f,label))
    path=d/('egl32-'+Path(f).name)
    path.write_bytes(read('cat /lib/'+f))
    deps=re.findall(r'\(NEEDED\).*?\[(.*?)\]',subprocess.check_output(['readelf','-d',path],text=True))
    stack.extend(sorted(set(deps)&libs))
    print(f,label.split(':')[2])
    seen.add(f)
