"""Extract the fixed, pointer-free prefix of Android hw_module_t from ELF files."""
from pathlib import Path
import struct,subprocess,re
def inspect(p):
    data=p.read_bytes()
    if data[:4]!=b'\x7fELF' or data[5]!=1:raise ValueError(p)
    wide=data[4]==2
    header='IIQQQQQQ' if wide else 'IIIIIIII'
    phoff=struct.unpack_from('<Q' if wide else '<I',data,32 if wide else 28)[0]
    step,count=struct.unpack_from('<HH',data,54 if wide else 42)
    symbols=subprocess.check_output(['readelf','-W','--dyn-syms',p],text=True)
    addr=int(re.search(r'\d+:\s+([0-9a-fA-F]+)\s+\d+\s+OBJECT\s+GLOBAL\s+DEFAULT\s+\d+\s+HMI$',symbols,re.M)[1],16)
    for i in range(count):
        ph=struct.unpack_from('<'+header,data,phoff+i*step)
        off,va,size=(ph[2],ph[3],ph[5]) if wide else (ph[1],ph[2],ph[4])
        if ph[0]==1 and va<=addr and addr+8<=va+size:
            tag,mod,hal=struct.unpack_from('<IHH',data,off+addr-va)
            print(p,'HMI',hex(tag),'module_api',hex(mod),'hal_api',hex(hal))
            return
    raise ValueError(p)
for root in ['cache/donors/RMX3511/vendor','cache/donors/P682LPN/vendor','cache/st03/vendor']:
    inspect(Path(root)/'lib/hw/audio.primary.ums9230.so')
    inspect(next((Path(root)/'lib64/hw').glob('hwcomposer.*.so')))
inspect(Path('cache/tree/system/lib/hw/audio.a2dp.default.so'))
