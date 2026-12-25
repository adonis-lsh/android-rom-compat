"""Translate DT_RELR metadata on disposable copies in the QEMU lab only.
Android Pie bionic libc/include/elf.h lines 251-254 uses experimental tag values.
"""
from pathlib import Path
import sys
mode=sys.argv[1] if len(sys.argv)>1 else 'board'
if mode not in ('p30','board'):raise ValueError(mode)
import struct
tags={36:0x6fffe000,35:0x6fffe001,37:0x6fffe003}
for f in sorted(Path(f'cache/{mode}-root/lab').glob('lib*/**/*.so')):
    assert not f.is_symlink() and f.stat().st_nlink==1
    b=bytearray(f.read_bytes())
    assert b[:4]==b'\x7fELF' and b[5]==1
    w=b[4]==2
    word='<Q' if w else '<I'
    width=struct.calcsize(word)
    phoff=struct.unpack_from(word,b,32 if w else 28)[0]
    step,count=struct.unpack_from('<HH',b,54 if w else 42)
    for i in range(count):
        ph=struct.unpack_from('<IIQQQQQQ' if w else '<IIIIIIII',b,phoff+i*step)
        if ph[0]!=2:continue
        off,size=(ph[2],ph[5]) if w else (ph[1],ph[4])
        found={}
        for j in range(off,off+size,width*2):
            tag=struct.unpack_from(word,b,j)[0]
            if tag==0:break
            if tag in tags:found[tag]=j
        if not found:continue
        assert found.keys()==tags.keys()
        assert struct.unpack_from(word,b,found[37]+width)[0]==width
        for tag,j in found.items():struct.pack_into(word,b,j,tags[tag])
        f.write_bytes(b)
        print(f.relative_to(Path('cache')/(mode+'-root')/'lab'))
