"""Read AOSP Pie headers and helper sources, with reproducible digests."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,hashlib,base64
root=Path('cache/sf')
targets={}
def add(project,path,dest):
    targets[dest]='https://android.googlesource.com/platform/'+project+'/+/android-9.0.0_r1/'+path+'?format=TEXT'
for name in ['property_info_serializer.cpp','trie_builder.cpp','trie_builder.h','trie_node_arena.h','trie_serializer.cpp','trie_serializer.h','include/property_info_serializer/property_info_serializer.h']:
    add('system/core','property_service/libpropertyinfoserializer/'+name,name)
add('system/core','property_service/libpropertyinfoparser/include/property_info_parser/property_info_parser.h','include/property_info_parser/property_info_parser.h')
add('system/core','property_service/libpropertyinfoparser/property_info_parser.cpp','property_info_parser.cpp')
add('hardware/libhardware','include/hardware/hwcomposer2.h','hwcomposer2.h')
add('hardware/interfaces','graphics/composer/2.1/utils/passthrough/include/composer-passthrough/2.1/HwcHal.h','HwcHal.h')
def fetch(name):
    dst=root/name
    dst.parent.mkdir(exist_ok=True,parents=True)
    if not dst.exists():
        dst.write_bytes(base64.b64decode(subprocess.check_output(['curl','-fsSL','--retry','2',targets[name]]),validate=True))
    return hashlib.sha256(dst.read_bytes()).hexdigest()+' '+targets[name]
with ThreadPoolExecutor(6) as pool:
    for line in pool.map(fetch,targets):print(line)
