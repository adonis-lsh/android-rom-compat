"""Static inventory only. Do not execute binaries from firmware."""
from pathlib import Path
import re, subprocess, xml.etree.ElementTree as ET
base=Path('cache/st03')
pie=Path('cache/tree/system')
v=base/'vendor'
print('PHH v123',next(x for x in (pie/'build.prop').read_text().splitlines() if x.startswith('ro.build.version.sdk=')))
for path in ['etc/vintf/compatibility_matrix*.xml','etc/selinux/mapping/*.cil','lib64/vndk*','lib/vndk*']:
    print(path,sorted(p.name for p in pie.glob(path)))
for h in ET.parse(pie/'etc/vintf/compatibility_matrix.3.xml').findall('hal'):
    if h.findtext('name') in ['android.hardware.'+s for s in ('audio','audio.effect','graphics.allocator','graphics.composer','sensors','graphics.mapper','camera.provider')]:
        print('FCM3',h.findtext('name'),[i.text for i in h.findall('version')],h.attrib)
for p in sorted((v/'etc').glob('fstab*')):
    for line in p.read_text().splitlines():
        if line.startswith(('system ','vendor ')):print(p.name,line)
mods=sorted(p.name for p in (base/'vendor_dlkm').rglob('*.ko'))
print('vendor_dlkm',len(mods),mods)
for p in sorted((v/'bin/hw').iterdir()):
    if p.is_symlink() or not p.is_file():continue
    with p.open('rb') as f: header=f.read(5)
    if header[:4]!=b'\x7fELF':continue
    lib='lib64' if header[4]==2 else 'lib'
    out=subprocess.check_output(['readelf','-d',p],text=True)
    deps=re.findall(r'NEEDED.*?\[(.*?)\]',out)
    missing=[n for n in deps if not any((r/lib).is_dir() and any((r/lib).rglob(n)) for r in (v,base/'odm',pie))]
    print(p.name,lib,'NEEDED',*deps,'MISSING_BY_NAME',*missing)
