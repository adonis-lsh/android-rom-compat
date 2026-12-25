"""Fetch only public UMS9230 metadata and selected HALs. Inspect without executing them."""
import subprocess as sp, concurrent.futures as cf, hashlib, pathlib, re, xml.etree.ElementTree as ET
base=pathlib.Path('cache/donors')
repos={
'RMX3511':('Dumpyard-Sarthak/realme_re549c_dump5679','c7db4068ffa7b30d1bdff01ccee90c4496c0ee8f'),
'P682LPN':('RadGoodNow/okbuddygsi-dumps-itel-P682LPN','6f7f23711f32f94ca508fb6f12f94cb357ef67b9'),
'S665L':('kAzusaa47dmp/itel_itel-s665l_dump','524a6754680b8e8e42a89bdad6b5059bcb23a79d')}
def fetch(args):
    m,p=args
    repo,ref=repos[m]
    out=base/m/'vendor'/p
    out.parent.mkdir(exist_ok=True,parents=True)
    if not out.exists():
        data=sp.check_output(['curl','-fsSL','--max-time','60','--retry','2',f'https://raw.githubusercontent.com/{repo}/{ref}/vendor/{p}'])
        out.write_bytes(data)
def report(m,v):
    print(m,*repos.get(m,()))
    for p in sorted(v.glob('*.prop')):
        for line in p.read_text().splitlines():
            if re.match(r'ro\.(product.vendor.model|board.platform|vendor.build.version.(sdk|release)|vndk.version|vendor.product.cpu.abilist|product.first_api_level|hardware.hwcomposer)=',line):print(p.name,line)
    print('policy',(v/'etc/selinux/plat_sepolicy_vers.txt').read_text().strip())
    doc=ET.parse(v/'etc/vintf/manifest.xml').getroot()
    print('target-level',doc.get('target-level'))
    for hal in doc.findall('hal'):
        name=hal.findtext('name')
        if name.startswith(('android.hardware.audio','android.hardware.graphics','android.hardware.camera.provider')):
            print(name,*[i.text for i in hal.findall('version')+hal.findall('fqname')])
    for p in [v/'lib/hw/audio.primary.ums9230.so',v/('lib64/hw/hwcomposer.'+('unisoc' if m=='ST03' else 'ums9230')+'.so')]:
        print(p.name,hashlib.sha256(p.read_bytes()).hexdigest())
        out=sp.check_output(['readelf','-dW',p],text=True)
        deps=re.findall(r'NEEDED.*?\[(.*?)\]',out)
        print('NEEDED',*deps)
        lib=p.parent.parent.name
        if pathlib.Path('cache/tree/system').exists():
            roots=[pathlib.Path(x)/lib for x in ('cache/tree/system','cache/st03/vendor','cache/st03/odm')]
            print('absent from Pie + ST03 Vendor + ODM by name',*[d for d in deps if not any(any(root.rglob(d)) for root in roots)])
        print(sp.check_output(['file','-b',p],text=True).strip())
        print('HMI exported',bool(re.search(r'GLOBAL +DEFAULT +\d+ HMI$',sp.check_output(['readelf','-Ws',p],text=True),re.M)))
with cf.ThreadPoolExecutor(6) as pool:
    list(pool.map(fetch,[(m,p) for m in repos for p in ['build.prop','etc/selinux/plat_sepolicy_vers.txt','etc/vintf/manifest.xml','lib/hw/audio.primary.ums9230.so','lib64/hw/hwcomposer.ums9230.so']+(['default.prop'] if m!='S665L' else [])]))
for m in repos:report(m,base/m/'vendor')
report('ST03',pathlib.Path('cache/st03/vendor'))
extra=['lib/'+x+'.so' for x in ('libalsa_utils','libaudiodump','libaudiomiscctl','libtinycompress_util','libunisocpreprocessing')]+['lib64/vendor.sprd.hardware.enhance@1.0.so']
for m in ['RMX3511','P682LPN']:
    with cf.ThreadPoolExecutor(5) as pool:
        list(pool.map(fetch,[(m,p) for p in extra]))
    for rel in extra:
        p=base/m/'vendor'/rel
        deps=re.findall(r'NEEDED.*?\[(.*?)\]',sp.check_output(['readelf','-dW',p],text=True))
        roots=[pathlib.Path(x)/p.parent.name for x in ('cache/tree/system','cache/st03/vendor','cache/st03/odm',base/m/'vendor')]
        print(m,rel,hashlib.sha256(p.read_bytes()).hexdigest(),'NEEDED',*deps,'MISSING',*[d for d in deps if not any(any(root.rglob(d)) for root in roots)])
