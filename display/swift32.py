"""Fetch selected public ARM32 EGL artifacts for offline QEMU testing only."""
from pathlib import Path
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import hashlib,subprocess
base=Path('cache/gfx/egl32')
base.mkdir(exist_ok=True,parents=True)
ref='3b97ed585e484395c455aca7338d7ddcbf955d9f'
blobs={'libEGL_swiftshader.so':'ac40d4fb0cf68db33ba7d621e0994e5a92ac0017','libGLESv1_CM_swiftshader.so':'64a3d8332574d727abb2ee466c4b45ab98bb5bef','libGLESv2_swiftshader.so':'27752fc95814ea90a590317451dbfd49a9819a8b'}
def fetch(name):
 url='https://raw.githubusercontent.com/uxazu/AEmulator/'+ref+'/app/src/main/assets/engines/n64-28/'+quote('system#lib#egl#'+name)
 b=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','60',url])
 assert b[:6]==b'\x7fELF\x01\x01' and b[18:20]==b'\x28\0'
 if hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest()!=blobs[name]:raise ValueError(name)
 (base/name).write_bytes(b)
 return hashlib.sha256(b).hexdigest()+' '+url
with ThreadPoolExecutor(3) as pool:
 for line in pool.map(fetch,blobs):print(line)
