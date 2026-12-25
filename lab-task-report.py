"""Send only serial BREAK and SysRq-t to a disposable QEMU board."""
import os, subprocess, time
with subprocess.Popen(['bash','vm-gold.sh','4.4','virtio'],stdin=subprocess.PIPE,
        env=dict(os.environ,RESUME_LAB='1',TASK_REPORT='1',LIMIT='295')) as p:
    start=time.monotonic()
    for delay in (178,258):
        try:
            p.wait(timeout=max(0, start+delay-time.monotonic()))
            break
        except subprocess.TimeoutExpired:
            p.stdin.write(b'\x01b')
            p.stdin.flush()
            time.sleep(.2)
            p.stdin.write(b't')
            p.stdin.flush()
    raise SystemExit(p.wait())
