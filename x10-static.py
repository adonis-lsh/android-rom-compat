"""Read-only X10A inventory and direct ELF dependency name comparison against V39."""
from pathlib import Path
import re, subprocess, xml.etree.ElementTree as ET
base=Path('cache/st03')
def read(cmd,part='system'):
    return subprocess.check_output(['debugfs','-R',cmd,'cache/x10a/'+part+'.img'],stderr=subprocess.DEVNULL,text=True)
def ls(path):
    for line in read('ls -p '+path).splitlines():
        fields=line.split('/')
        if len(fields)>6 and fields[5] not in ('','.','..'):
            yield fields[5], fields[2].startswith('04')
for part,path in [('system','/system/build.prop'),('vendor','/build.prop')]:
    print(part)
    for line in read('cat '+path,part).splitlines():
        if re.match(r'ro\.(product\.(device|model|cpu.abilist.*)|build.version.(sdk|release|incremental)|.*fingerprint|board.platform|vndk.version|treble.enabled|zygote|.*mico.*version)=',line):
            print(line)
print('Vendor SEPolicy',read('cat /etc/selinux/plat_sepolicy_vers.txt','vendor').strip())
for label,xml in [('X10A',read('cat /etc/vintf/manifest.xml','vendor')),('V39',(base/'vendor/etc/vintf/manifest.xml').read_text())]:
    doc=ET.fromstring(xml)
    print(label,doc.attrib)
    for h in doc.findall('hal'):
        print(h.findtext('name'),','.join(n.text for n in h.findall('version')),','.join(n.text for n in h.findall('fqname')))
for folder in ['app','priv-app','etc/vintf','etc/selinux/mapping','etc/init']:
    print(folder,sorted(n for n,_ in ls('/system/'+folder)))
def libs(path):
    for name,d in ls(path):
        if d:
            yield from libs(path+'/'+name)
        else:
            yield name
available={}
for lib in ['lib','lib64']:
    print(lib,sorted(n for n,d in ls('/system/'+lib) if d))
    available[lib]=set(libs('/system/'+lib))
    for p in ['vendor','odm']:
        available[lib].update(i.name for i in (base/p/lib).rglob('*') if not i.is_dir())
count=bad=0
for p in sorted((base/'vendor/bin/hw').iterdir()):
    if p.is_symlink() or not p.is_file(): continue
    with p.open('rb') as f: header=f.read(5)
    if header[:4]!=b'\x7fELF':continue
    lib='lib64' if header[4]==2 else 'lib'
    deps=re.findall(r'NEEDED.*?\[(.*?)\]',subprocess.check_output(['readelf','-d',p],text=True))
    missing=sorted(set(deps)-available[lib])
    count+=1
    bad+=bool(missing)
    print(p.name,lib,'MISSING_BY_NAME',*missing)
print('V39 executables',count,'with missing names',bad)
