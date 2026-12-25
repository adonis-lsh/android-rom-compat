"""Summarize isolated Android runs. Missing exit records do not prove functionality."""
from pathlib import Path
import re, sys, collections
for path in map(Path,sys.argv[1:]):
    lines=path.read_text(errors='replace').splitlines()
    print(path.name)
    for service in ['vendor.keymaster-3-0','keystore','vendor.gatekeeper-1-0','vendor.camera-provider-2-4','vendor.sensors-hal-1-0','audioserver','netd','zygote','zygote_secondary','surfaceflinger','vendor.media.omx','vendor.gnss_service','virt_check','update_engine']:
        a=sum(f"starting service '{service}'" in line for line in lines)
        b=collections.Counter(m[1] for line in lines if (m:=re.search(fr"Service '{re.escape(service)}' .*?(received signal \d+|exited with status \d+)",line)))
        print(service,'starts',a,'exits',dict(b))
    for prop in ['sys.rescue_boot_count','service.bootanim.exit','sys.boot_completed']:
        print(prop,[m[1] for line in lines if (m:=re.search(fr'PropSet \[{re.escape(prop)}\]=\[(\d+)\]',line))])
    print('timeout',any('(timeout)' in line for line in lines))
