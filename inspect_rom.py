"""Inventory an extracted system tree without executing binaries."""
import sys, re, subprocess, xml.etree.ElementTree as ET
from pathlib import Path
root=Path(sys.argv[1])
def xml(p):
    doc=ET.parse(p).getroot()
    for h in doc.findall('hal'):
        print(p.name, h.get('format','hidl'),h.findtext('name'),
              ','.join(v.text for v in h.findall('version')),
              h.get('optional','-'),','.join(i.findtext('name')+'/'+j.text
              for i in h.findall('interface') for j in i if j.tag.endswith('instance')),
              ','.join(v.text for v in h.findall('fqname')))
for p in sorted((root/'etc/vintf').glob('*.xml')):xml(p)
for p in sys.argv[2:]:xml(Path(p))
for line in (root/'build.prop').read_text().splitlines():
    if re.match(r'ro\.(build\.version\.(sdk|release)|build.fingerprint|product.cpu.abilist|vndk)',line):print(line)
for d in ['lib','lib64','etc/selinux/mapping']:
    print(d,sorted(x.name for x in (root/d).glob('*' if 'mapping' in d else 'vndk*')))
for p in sorted((root/'etc/init').rglob('*.rc')):
    for line in p.read_text(errors='replace').splitlines():
        if line.startswith('service '):print('rc',p.name,line)
for p in sorted((root/'bin').iterdir()):
    if p.is_symlink() or not p.is_file():continue
    with p.open('rb') as f:hdr=f.read(5)
    if hdr[:4]!=b'\x7fELF':continue
    lib='lib64' if hdr[4]==2 else 'lib'
    out=subprocess.check_output(['readelf','-dW',p],text=True)
    deps=re.findall(r'NEEDED.*?\[(.*?)\]',out)
    print('elf',p.name,lib,*deps)
    for dep in deps:
        if not (root/lib/dep).exists():print('outside-top-level',p.name,lib,dep)
