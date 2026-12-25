"""Report build, policy and device HAL declarations from a vendor directory."""
import sys, re, pathlib, xml.etree.ElementTree as ET
p=pathlib.Path(sys.argv[1]).resolve(strict=True)
def valid(f):
    return f.resolve().is_relative_to(p) and f.is_file()
for f in [p/'build.prop',p/'default.prop',p/'etc/build.prop']:
    if valid(f):
        print(f.relative_to(p))
        for line in f.read_text(errors='replace').splitlines():
            if re.match(r'^ro\.(vendor\.build\.version\.|vendor\.product\.cpu\.|product\.vendor\.|vndk\.|vendor\.vndk\.|board\.|hardware|treble\.|product\.first_api_level)',line):
                print(line)
policy=p/'etc/selinux/plat_sepolicy_vers.txt'
if valid(policy): print('Vendor platform sepolicy',policy.read_text().strip())
for f in [p/'manifest.xml',*sorted((p/'etc/vintf').rglob('*.xml'))]:
    if not valid(f):continue
    try:doc=ET.parse(f).getroot()
    except ET.ParseError as e:
        print(f.name,e)
        continue
    print(f.relative_to(p),doc.tag,doc.attrib)
    for h in doc.findall('hal'):
        print(h.get('format','hidl'),h.findtext('name'),*[x.text for x in h.findall('version')],*[x.text for x in h.findall('fqname')],*[i.findtext('name','')+'/'+j.text for i in h.findall('interface') for j in i.findall('instance')])
for sub in ['lib/hw','lib64/hw','bin/hw','lib/modules']:
    print(sub,sorted(x.name for x in (p/sub).glob('*') if valid(x)))
