"""Summarize CPU ticks from Android bootchart without exporting the raw process list."""
import re,sys
from collections import defaultdict
rows=defaultdict(list)
stamp=None
for line in sys.stdin:
    line=line.strip()
    if line.isdigit():
        stamp=int(line)
    elif (m:=re.match(r'^(\d+) \((.*)\) (.*)$',line)) and stamp is not None:
        fields=m[3].split()
        if len(fields)<13: continue
        name=m[2].split('/')[-1]
        rows[name,m[1]].append((stamp,int(fields[11])+int(fields[12]),fields[0]))
print('name pid | first stamp, ticks, state | last stamp, ticks, state | samples')
for (name,pid),v in sorted(rows.items()):
    if name in {'system_server','main','keystore','logd','audioserver','surfaceflinger','netd','zygote','zygote64','installd','vold','init','hwservicemanager','servicemanager','dex2oat','gatekeeperd','com.xiaomi.mico.romupdate'}:
        print(name,pid,v[0],v[-1],len(v))
        if name=="system_server" and len(v)>=80: print("last 80 samples",v[-80],v[-1],"CPU tick delta",v[-1][1]-v[-80][1])
