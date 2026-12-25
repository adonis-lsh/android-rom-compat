"""Compare Android init service lifetimes. Optional SysRq file is reduced to symbolic stacks."""
import re, sys
from pathlib import Path
from collections import Counter
for name in sys.argv[1:]:
    print(Path(name).name)
    lines=Path(name).read_text(errors='replace').splitlines()
    starts=Counter()
    stops=Counter()
    report=0
    frames=None
    for line in lines:
        if m:=re.search(r"init: starting service '([^']+)'",line):
            starts[m[1]]+=1
        if m:=re.search(r"init: Service '([^']+)' .*?(exited with status -?\d+|received signal \d+)",line):
            stops[m[1],m[2]]+=1
        if 'SysRq : Show State' in line:
            report+=1
            print('snapshot',report)
        if not report: continue
        if m:=re.match(r'^(.{15,16}?)\s+([A-Z])\s+(?:[0-9a-f]+|running task)\s+\d+\s+(\d+)\s+(\d+)',line):
            comm=m[1].strip()
            if frames: print(' '.join(frames))
            frames=None
            if comm in {'system_server','keystore','surfaceflinger','audioserver','zygote','zygote64','netd','servicemanager','hwservicemanage','vold','installd','gatekeeperd','sensorservice','android.ui','android.display','android.fg','android.bg','android.io','android.anim','watchdog','main','android.anim.lf','SensorService'}:
                frames=[comm,m[2],m[3],m[4]]
        elif frames is not None:
            if m:=re.match(r'^\[<[0-9a-f]+>\] (\w+)\+',line):
                frames.append(m[1])
            elif line!='Call trace:':
                print(' '.join(frames))
                frames=None
    print('service starts | exits')
    for svc in sorted(set(x[0] for x in stops if not x[0].startswith('exec '))|{
        'vpud','fuelgauged','vendor.audio-hal-4-0','bootanim','audioserver','surfaceflinger','zygote','netd','virt_check'}):
        print(svc,starts[svc],[(k[1],v) for k,v in stops.items() if k[0]==svc])
    print('sys.boot_completed=1',sum('PropSet [sys.boot_completed]=[1]' in l for l in lines))
