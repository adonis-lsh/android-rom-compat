"""Collect selected V39 objects and recursively include local dependencies missing in Pie."""
from pathlib import Path
import sys
mode=sys.argv[1] if len(sys.argv)>1 else 'board'
if mode not in ('p30','board'):raise ValueError(mode)
import re,subprocess,shutil
v=Path('cache/st03/vendor')
pie=Path('cache/tree/system')
dst=Path(f'cache/{mode}-root/lab')
objects={'hw/'+name+'.so':'HMI' for name in 'vibrator.default thermal.default power.default gralloc.default gps.default audio.usb.default camera.unisoc hwcomposer.unisoc audio.r_submix.default audio.primary.ums9230'.split()}
objects.update({'hw/libwifi-hal-unisoc.so':'init_wifi_vendor_hal_func_table','hw/android.hardware.graphics.mapper@4.0-impl-arm.so':'HIDL_FETCH_IMapper','android.hardware.sensors@2.X-sprd_subhal.so':'sensorsHalGetSubHal_2_1','hw/android.hardware.camera.provider@2.4-impl-sprd.so':'HIDL_FETCH_ICameraProvider'})
objects.update({'hw/sensors.unisoc.so':'HMI','libbt-vendor.so':'BLUETOOTH_VENDOR_LIB_INTERFACE'})
if mode=='p30':
    objects={'egl/libGLES_mali.so':'eglGetDisplay','libdrm.so':'drmModeAtomicCommit','hw/android.hardware.graphics.allocator@4.0-impl-arm.so':'HIDL_FETCH_IAllocator','hw/android.hardware.graphics.mapper@4.0-impl-arm.so':'HIDL_FETCH_IMapper'}
todo=[]
with (dst/'cases').open('w') as out:
    for lib,arch in [('lib','32'),('lib64','64')]:
        for name,symbol in objects.items():
            p=v/lib/name
            if not p.is_file():p=Path("cache/st03/odm")/lib/name
            if not p.is_file():continue
            if not re.search(' '+symbol+'$',subprocess.check_output(['readelf','-W','--dyn-syms',p],text=True),re.M):continue
            print(lib,arch,name,symbol,file=out)
            todo.append((lib,name))
seen=set()
while todo:
    lib,name=todo.pop()
    if (lib,name) in seen:continue
    seen.add((lib,name))
    f=v/lib/name
    if not f.is_file():f=Path("cache/st03/odm")/lib/name
    target=dst/lib/name
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(f,target)
    deps=re.findall(r'NEEDED.*?\[(.*?)\]',subprocess.check_output(['readelf','-Wd',f],text=True))
    for d in deps:
        if any((pie/lib/sub/d).is_file() for sub in ['','vndk-28','vndk-sp-28']):continue
        if (v/lib/d).is_file() or (Path("cache/st03/odm")/lib/d).is_file():todo.append((lib,d))
