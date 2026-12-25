from pathlib import Path
import subprocess as sp, concurrent.futures as cf, hashlib
sources={'RMX3511':'Dumpyard-Sarthak/realme_re549c_dump5679/c7db4068ffa7b30d1bdff01ccee90c4496c0ee8f',
         'P682LPN':'RadGoodNow/okbuddygsi-dumps-itel-P682LPN/6f7f23711f32f94ca508fb6f12f94cb357ef67b9'}
paths='lib/libatci lib/libtinycompress lib/libalsautils lib/libtinyxml lib64/libmemion lib64/libdrm lib64/libpowerhal_cli'.split()
paths+='lib/vendor.sprd.hardware.radio@1.0 lib64/vendor.unisoc.hardware.power-V1-ndk_platform system/lib64/libbinder_ndk system/lib64/android.hardware.power-V1-ndk_platform'.split()
paths+='lib/libpowerhal_cli lib/vendor.unisoc.hardware.power-V1-ndk_platform system/lib/libbinder_ndk system/lib/android.hardware.power-V1-ndk_platform system/lib/libandroid_runtime_lazy system/lib64/libandroid_runtime_lazy'.split()
paths+='system/lib/libutils system/lib64/libutils'.split()
def download(pair):
    d,rel=pair
    p=Path('cache/hal-root/lab')/('old-'+d)/(rel+'.so')
    if rel.endswith('/libutils'): p=Path('cache/hal-root/lab')/('utils-'+d)/(rel[7:]+'.so')
    p.parent.mkdir(exist_ok=True,parents=True)
    remote='system/'+rel if rel.startswith('system/') else 'vendor/'+rel
    if not p.exists():
        data=sp.check_output(['curl','-fsSL','--max-time','60','--retry','2',f'https://raw.githubusercontent.com/{sources[d]}/{remote}.so'])
        if not data.startswith(b'\x7fELF'):raise ValueError(rel)
        p.write_bytes(data)
    return hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)
with cf.ThreadPoolExecutor(6) as pool:
    for s in pool.map(download,[(d,p) for d in sources for p in paths]):print(s)
