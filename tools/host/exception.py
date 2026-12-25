from pathlib import Path
import struct, datetime
for f in sorted(Path('cache/ww12/drive_c/users').rglob('*.dmp'),key=lambda p:p.stat().st_mtime):
 with f.open('rb') as h:
  sig,v,n,offset,crc,t=struct.unpack('<4s5I',h.read(24))
  if sig!=b'MDMP':continue
  h.seek(offset)
  entries=list(struct.iter_unpack('<III',h.read(12*n)))
  for kind,size,pos in entries:
   if kind==6:
    h.seek(pos+8);code=struct.unpack('<I',h.read(4))[0]
    print(datetime.datetime.fromtimestamp(t,datetime.timezone.utc).isoformat(), 'exception',hex(code))
