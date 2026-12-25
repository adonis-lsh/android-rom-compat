"""Suppress generated lab network values from the shareable serial transcript."""
import re,sys
from pathlib import Path
for name in sys.argv[1:]:
    p=Path(name)
    data=p.read_bytes()
    updated=re.sub(rb'(\[persist\.netd\.stable_secret\]=\[)[^\r\n\]]*(\])',rb'\1redacted\2',data)
    if updated!=data:
        p.write_bytes(updated)
