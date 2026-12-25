"""Report only transitions visible on the Android init kernel console."""
import re
from pathlib import Path
for name in ['510-stock','510-ram','510-board','510-check','gold44','gold44-lab','resume']:
    logs=Path('logs/x10-'+name+'.txt').read_text(errors='replace')
    print(name)
    for service in ['lmkd','netd','zygote','surfaceflinger','bootanim','virt_check']:
        started=logs.count("starting service '"+service+"'")
        exit_events=re.findall("Service '"+service+"' .+? (received signal [0-9]+|exited with status [0-9]+)",logs)
        print(service,'starts logged',started,'exit events',exit_events)
    print('boot completion markers',len(re.findall(r'sys\.boot_completed(?:\]=\[|=)1',logs)))
    print('check activity mentions',logs.count('CheckUpdateActivity'))
    print('QEMU timeout', '(timeout)' in logs)
