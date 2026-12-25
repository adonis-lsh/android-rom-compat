"""Verify public OTA metadata. Optionally download and unpack X08A system."""
import base64, bz2, hashlib, json, lzma, struct, subprocess, sys
from pathlib import Path
from collections import Counter

root = Path('cache/cdn')
root.mkdir(parents=True, exist_ok=True)
source = 'https://raw.githubusercontent.com/azwhikaru/OpenMico_php/3bac0e63362fa29b1d721a7ed1eb073f81369a18/data/firmwares.json'

def get(name, url, *args):
    path = root / name
    if not path.exists():
        tmp = path.with_suffix('.part')
        subprocess.run(['curl','-fsSL','--max-time','300',*args,url,'-o',str(tmp)],check=True)
        tmp.replace(path)
    return path

from payload_io import fields, many, check, digest, extract

print(source)
for row in json.loads(get('fw', source).read_text()):
    url = row['link']
    extra = json.loads(row['extra'])
    print(row['hardware'], row['version'], url)
    name = url.split('/')[-1]
    head = get(name,url,'-r','0-150000','-D',str(root/(name+'.h')),'--max-filesize','2000000').read_bytes()
    headers = (root/(name+'.h')).read_text().lower()
    cr = [l for l in headers.splitlines() if l.startswith('content-range:')][-1]
    print(cr)
    check(cr.split('/')[-1], extra['FILE_SIZE'])
    magic, version, length, sig = struct.unpack('>4sQQI',head[:24])
    check((magic,version),(b'CrAU',2))
    end = 24+length
    check(end,int(extra['METADATA_SIZE']))
    h = hashlib.sha256(head[:end])
    check(h.digest(),base64.b64decode(extra['METADATA_HASH']))
    print('CrAU v2 metadata SHA256 OK', h.hexdigest())
    manifest = head[24:end]
    for part in many(manifest,13):
        p = dict(fields(part))
        title = p[1].decode()
        info = dict(fields(p[7]))
        ops = many(part,8)
        print(title, info[1], 'old_info',6 in p,'op_types',dict(Counter(dict(fields(o))[1] for o in ops)))
        if '--system' in sys.argv and title in ('system','vendor') and row['hardware']=='X08A':
            full = get('x08a.full',url)
            check(digest(full),base64.b64decode(extra['FILE_HASH']))
            extract(root/f'x08a.{title}.img',full,end+sig,dict(fields(manifest)).get(3,4096),info,ops)
