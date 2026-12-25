"""Verify the actual capture pipeline for both opaque and nonopaque test pixels."""
from pathlib import Path
import tempfile, socket, subprocess as sp, sys, time
with tempfile.TemporaryDirectory() as folder:
    d=Path(folder)
    with (d/'events').open('w') as log:
        p=sp.Popen([sys.executable,'display/read.py',folder,'8','6'],stdout=log)
        try:
            with socket.socket(socket.AF_UNIX) as c:
                c.settimeout(2)
                for _ in range(200):
                    if (d/'panel').exists():break
                    time.sleep(.01)
                c.connect(str(d/'panel'))
                for alpha in (255,64):
                    c.sendall(b'X10ARGBA'+bytes([alpha,22,33,alpha])*48)
            assert p.wait(timeout=3)==0
        finally:
            if p.poll() is None:p.kill();p.wait()
    result=sp.check_output([sys.executable,'display/evidence.py',d/'screen.png',d/'events'])
    assert b'RGB matched, alpha unverified' in result
    print('PASS nonopaque frame RGB only')
    (d/'events').write_text((d/'events').read_text().split(' rgb=')[0])
    assert sp.run([sys.executable,'display/evidence.py',d/'screen.png',d/'events'],capture_output=True).returncode!=0
    print('PASS unrelated frame rejected')
