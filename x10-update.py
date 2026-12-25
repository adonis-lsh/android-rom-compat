"""Read X10A build timestamps and update app manifest (pyaxmlparser 0.3.31)."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
from subprocess import check_output
import tempfile
from pyaxmlparser import APK

root=Path("cache/x10a")
for part,prop in [('system','/system/build.prop'),('vendor','/build.prop')]:
    print(part)
    props=check_output(['debugfs','-R','cat '+prop,root/(part+'.img')],text=True)
    for line in props.splitlines():
        key,_,value=line.partition('=')
        if key in ('ro.build.version.sdk','ro.build.version.release','ro.build.version.security_patch','ro.mi.sw_ver','ro.build.date','ro.vendor.build.date','ro.build.date.utc','ro.vendor.build.date.utc'):
            print(line)
            if key.endswith('.utc'):
                print('Beijing',datetime.fromtimestamp(int(value),timezone(timedelta(hours=8))))
with tempfile.TemporaryDirectory() as d:
    apk=Path(d)/'update.apk'
    check_output(['debugfs','-R',f'dump /system/priv-app/MicoRomUpdate/MicoRomUpdate.apk {apk}',root/'system.img'])
    a=APK(str(apk))
    print(a.package,a.version_name,'main',a.get_main_activity())
    print(a.get_activities(),a.get_services())
    print('INTERNET', 'android.permission.INTERNET' in a.get_permissions())
