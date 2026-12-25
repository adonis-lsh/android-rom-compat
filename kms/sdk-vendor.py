from pathlib import Path
import hashlib,zipfile,subprocess,xml.etree.ElementTree as ET
root=Path("cache/sf")
url="https://dl.google.com/android/repository/sys-img/android/"
def fetch(name,start,stop):
    return subprocess.check_output(["curl","-fsSL","--retry","2","--max-time","60","-r",f"{start}-{stop-1}","--max-filesize",str(stop-start),url+name])
for item in ET.parse(root/"sdk.xml").iter("remotePackage"):
    if item.attrib["path"]=="system-images;android-28;default;arm64-v8a":break
else:raise ValueError("SDK not listed")
name=item.findtext(".//url")
size=int(item.findtext(".//size"))
print(url+name,size)
archive=root/'pie-sdk.sparse.zip'
with archive.open("wb") as f:
    f.seek(size-65536)
    f.write(fetch(name,size-65536,size))
with zipfile.ZipFile(archive) as z:
    info=z.getinfo('arm64-v8a/vendor.img')
with archive.open('r+b') as f:
    f.seek(info.header_offset)
    while f.tell()<size-65536:
        data=fetch(name,f.tell(),min(size-65536,f.tell()+4194304))
        if not data:raise EOFError()
        f.write(data)
with zipfile.ZipFile(archive) as z:
    b=z.read(info.filename)
    print(info.filename,len(b),hex(info.CRC),hashlib.sha256(b).hexdigest())
    (root/'pie-vendor.img').write_bytes(b)
import struct
assert b[512:520]==b'EFI PART'
offset=512*struct.unpack_from('<Q',b,512+72)[0]
start,end=struct.unpack_from('<QQ',b,offset+32)
part=b[512*start:512*(end+1)]
assert part[1080:1082]==b'\x53\xef'
print("GPT",start,end,hashlib.sha256(part).hexdigest())
(root/'vendor.ext4').write_bytes(part)
