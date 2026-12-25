"""Observe init events and non-sensitive markers in an empty emulator disk only."""
from pathlib import Path
import subprocess, time, re, sys
log=Path(sys.argv[2] if len(sys.argv)>2 else 'logs/x10-resume.txt')
image=Path(sys.argv[1])
assert image.parent in (Path('cache/goldfish'),Path('/dev/shm')) and image.name.startswith('data.')
def ls(p):
    r=subprocess.run(['debugfs','-c','-R','ls -p '+p,str(image)],capture_output=True)
    return {i[5]:i[6] for l in r.stdout.decode(errors='replace').splitlines() if len(i:=l.split('/'))>6 and i[5] not in ('.','..')}
start=time.monotonic()
last=None
while image.exists():
    data=log.read_text(errors='replace')
    user=ls('/system/users/0')
    drop=ls('/system/dropbox')
    names=ls('/system')
    markers={n for n in names if n in ('packages.xml','batterystats.bin','display-manager-state.xml','registered_services','notification_policy.xml','device_policies.xml','users','dropbox','usagestats','sync','appops.xml','job','netstats','procstats','package_cache','package-usage.list')}
    state=(len(names),len(drop),len(user),sorted(markers),len(ls('/data/com.xiaomi.mico.romupdate')),data.count("Service 'zygote'"),data.count("Service 'netd'"),data.count('sys.boot_completed'),data.count('virt_check'))
    if last!=state:
        print('observer elapsed seconds',round(time.monotonic()-start),'system entries, dropbox, user entries, markers, updater entries, zygote events, netd events, boot events, check events:',state,flush=True)
        last=state
    if 'sys.boot_completed' in data or 'virt_check' in data:
        print('Inspect init for actual result',flush=True)
        break
    time.sleep(10)
