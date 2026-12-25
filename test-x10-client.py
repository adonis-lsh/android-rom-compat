"""Only exercises control flow and UI parsing with simulated adb outputs."""
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
import runpy
client=runpy.run_path('x10-client.py')
def execute(replies):
    out=StringIO()
    with patch('subprocess.check_output',side_effect=replies) as mock,patch('time.sleep'),redirect_stdout(out):
        try: client['main']()
        except SystemExit as e: print(e)
    return out.getvalue(), [c.args[0][1:] for c in mock.call_args_list]
one='List of devices attached\nmock device'
out,calls=execute(['List of devices attached'])
assert len(calls)==1
out,calls=execute([one,'X08A'])
assert len(calls)==2
out,calls=execute([one,'X10A','mico_x10a','2.11.3','stable','28','1','Status: ok',
    '<hierarchy><node package="com.xiaomi.mico.romupdate" text="version 2.11.3"/><node package="other" text="9.9.9"/></hierarchy>'])
assert '2.11.3' in out.splitlines()[-1] and '9.9.9' not in out
assert calls[-2][-1]=='com.xiaomi.mico.romupdate/.CheckUpdateActivity'
assert all('performUpdate' not in str(c) for c in calls)
print('Mock tests passed: no device, wrong model, updater UI filtering')
