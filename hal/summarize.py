"""Summarize complete serial runs. Reject duplicate or missing results."""
from pathlib import Path
import collections,sys
lines=Path(sys.argv[1]).read_text().splitlines()
if "LAB DONE" not in lines:raise ValueError("incomplete run")
rows={}
for i,line in enumerate(lines):
    if line.startswith(('CONTROL ','PIE_HMI ','PART ','TRANSPORT ','GROUP ','TEST ')):
        if line in rows or not lines[i+2].startswith('exit='):raise ValueError(line)
        rows[line]=(lines[i+1],int(lines[i+2][5:]))
counts=collections.Counter(k.split()[0] for k in rows)
if counts!=dict(CONTROL=2,PIE_HMI=2,PART=12,TRANSPORT=2,GROUP=2,TEST=20):raise ValueError(counts)
for label,n in counts.items():
    good=sum(code==0 and msg.startswith('OK ') for k,(msg,code) in rows.items() if k.split()[0]==label)
    print(label,good,'/',n)
