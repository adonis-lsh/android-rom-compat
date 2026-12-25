from pathlib import Path
from collections import Counter
def parse(path):
    result={}
    raw=Path(path).read_text()
    assert 'BOARD DONE' in raw
    for line in raw.splitlines():
        if line.startswith(('TEST ','CONTROL ')):
            key=line
            assert key not in result
        if line.startswith('exit='):
            result[key]=int(line[5:])
    assert result.pop('CONTROL 32')==result.pop('CONTROL 64')==0
    return result
base=parse('logs/board-run.txt')
trial=parse('logs/board-relr.txt')
assert base.keys()==trial.keys()
print('0=probe passed 2=dlopen failed 3=dlsym failed 4=pointer check failed 139=SIGSEGV')
print('Pie baseline',Counter(base.values()))
print('Pie RELR',Counter(trial.values()))
for name in base: print(base[name],trial[name],name)
