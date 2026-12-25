"""Match init events with new system_server crash records from lab-disk-review."""
from pathlib import Path
import re
for run in ('noir','noir-ipc','noir-nosensors','noir-alarm'):
    s=Path('logs/'+run+'.txt').read_text(errors='replace')
    review=Path('logs/'+run+'-disk.txt').read_text(errors='replace')
    print(run)
    for name,expr in [
        ('IR requests',r"interface_start' for 'android.hardware.ir@"),
        ('sensor requests',r"interface_start' for 'android.hardware.sensors@"),
        ('rescue boot counts',r'PropSet \[sys.rescue_boot_count\]=\[(\d+)\]'),
        ('zygote exits',r"Service 'zygote' .*?(received signal \d+|exited with status \d+)"),
        ('netd exits',r"Service 'netd' .*?(received signal \d+|exited with status \d+)"),
        ('boot completed',r'PropSet \[sys.boot_completed\]=\[1\]'),
        ('update check',r"starting service 'virt_check'")]:
        matches=re.findall(expr,s)
        print(name, matches if '(' in expr else len(matches))
    for part in review.split('pid: ')[1:]:
        if 'name: system_server ' not in part.splitlines()[0]:continue
        print(part.splitlines()[0],part.splitlines()[1])
        for line in part.splitlines():
            if '.vdex' in line or '__stack_chk_fail' in line: print(line.strip())
    print()
