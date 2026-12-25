"""Fetch selected public ARM64 EGL artifacts for offline QEMU testing only."""
from pathlib import Path
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import hashlib,subprocess
base=Path('cache/gfx/egl')
base.mkdir(exist_ok=True,parents=True)
ref='3b97ed585e484395c455aca7338d7ddcbf955d9f'
blobs={'libEGL_swiftshader.so': '6b15a5115faf94fdc16b8416c6ac885b8ad0226d', 'libGLESv1_CM_ss.so': '102d8a6c8ea5483f9739ecc4e83694c2dc5f8a1c', 'libGLESv1_CM_swiftshader.so': 'e8cfbd24e0b8dbe9dd6e27926bff72470c076b8f', 'libGLESv2_swiftshader.so': '8750934e360a35c5110e51082719e730dabb3a50'}
def fetch(name):
 url='https://raw.githubusercontent.com/uxazu/AEmulator/'+ref+'/app/src/main/assets/engines/n64-gl/'+quote('system#lib64#egl#'+name)
 b=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','60',url])
 assert b[:6]==b'\x7fELF\x02\x01' and b[18:20]==b'\xb7\0'
 if hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest()!=blobs[name]:raise ValueError(name)
 (base/name).write_bytes(b)
 return hashlib.sha256(b).hexdigest()+' '+url
with ThreadPoolExecutor(3) as pool:
 for line in pool.map(fetch,['libEGL_swiftshader.so','libGLESv1_CM_swiftshader.so','libGLESv2_swiftshader.so','libGLESv1_CM_ss.so']):print(line)
