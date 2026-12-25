"""Validate observed lab capabilities independently of Android boot status."""
from pathlib import Path
import sys,re
for arg in sys.argv[1:]:
    s=Path(arg).read_text(errors='replace')
    print(arg)
    def count(p): return len(re.findall(p,s,re.M))
    for title,pattern in [
        ('OP-TEE version and shared memory',r'TEE_IOC_VERSION OP-TEE OK; TEE_IOC_SHM_ALLOC 4096 OK'),
        ('RPMB char device',r'^c\S+.* /dev/mmcblk0rpmb$'),
        ('ordinary MMC read',r'MMC media read OK'),
        ('failed reserved memory',r'failed to reserve memory'),
        ('X10A system mounted',r'ro.product.model=X10A'),
        ('vendor policy loaded',r'Loaded policy from /vendor/etc/selinux/precompiled_sepolicy'),
        ('module load failures',r'^cannot load '),
        ('kernel panic',r'Kernel panic'),
        ('boot completed',r'PropSet \[sys.boot_completed\]=\[1\]'),
        ('check launched',r"starting service 'virt_check'")]:
        print(title,count(pattern))
    for svc in ('vendor.keymaster-3-0','rpmb_svc','netd','zygote','surfaceflinger','bootanim'):
        events=re.findall(r"Service '"+re.escape(svc)+r"' .*?(exited with status -?\d+|received signal \d+)",s)
        print(svc,{k:events.count(k) for k in sorted(set(events))})
