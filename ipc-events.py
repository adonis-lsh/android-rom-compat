"""Reduce lab Binder metadata to endpoint IDs. Never log buffer addresses or contents."""
import re,sys
for line in sys.stdin:
    if 'binder: ' in line:
        m=re.search(r'binder: (\d+:\d+ BC_(?:TRANSACTION|REPLY) \d+ -> \d+(?::\d+)?)',line)
        if m: print(m[1])
    elif 'init: ' in line or 'cache/goldfish/data.' in line or 'timeout)' in line:
        print(line.rstrip())
