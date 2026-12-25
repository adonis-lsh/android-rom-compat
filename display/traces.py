"""Print only thread state and selected stack labels from new lab ANR reports."""
from pathlib import Path
import re, sys, tempfile, os, subprocess as sp, hashlib

def scan(name):
    p=Path(name)
    if not (re.fullmatch(r'/dev/shm/resume-\d+\.ext4',name) and not p.is_symlink()
            and p.is_file() and p.stat().st_uid==os.getuid() and p.stat().st_nlink==1):
        raise ValueError('Use a stopped lab disk')
    result={}
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        t=d+'/disk'
        sp.run(['cp','--sparse=always',name,t],check=True)
        if sp.run(['e2fsck','-p',t],stdout=sp.DEVNULL).returncode not in (0,1):
            raise ValueError('Filesystem')
        def fs(cmd):
            return sp.check_output(['debugfs','-R',cmd,t],stderr=sp.DEVNULL)
        for f in re.findall(rb'/((?:anr_|trace_)[\d_-]+)/\d+/',fs('ls -p /anr')):
            a=fs('cat /anr/'+f.decode())
            entry=[]
            for part in re.split(rb'(?m)^----- pid ',a):
                process=re.search(rb'(?m)^Cmd line: (system_server|com\.xiaomi\.mico\.(?:settings|romupdate))$',part)
                if not process:continue
                for thread in re.finditer(rb'(?m)^"(android.ui|InputDispatcher|InputReader|RenderThread|main)"[^\n]*tid=\d+[^\n]*\n((?: [^\n]*\n)+)',part):
                    body=thread[2]
                    times=re.search(rb'state=(\w) schedstat=\( (\d+) (\d+)',body)
                    if not times:continue
                    tags=[s.decode() for s in (b'ThreadedRenderer.nSetStopped',b'libGLESv2_swiftshader',b'llvm::',b'__epoll_pwait',b'MessageQueue.nativePollOnce',b'SkiaOpenGLPipeline') if s in body]
                    entry.append((process[1].decode(),thread[1].decode(),times[1].decode(),int(times[2]),int(times[3]),','.join(tags) or '-'))
            result[f.decode(),hashlib.sha256(a).digest()]=entry
    return result
before=scan(sys.argv[1])
after=scan(sys.argv[2])
print('trace process thread state cumulative_cpu_ns cumulative_runnable_wait_ns stack_labels')
for key,rows in after.items():
    if key not in before:
        for row in rows:print(key[0],*row)
