"""Common protobuf reader and full OTA extractor."""
import bz2, hashlib, lzma

def fields(data):
    def varint():
        v = 0
        for shift in range(0,70,7):
            c = next(it)
            v |= (c & 127) << shift
            if c < 128:
                return v
        raise ValueError('bad varint')
    from io import BytesIO
    buf = BytesIO(data)
    it = iter(lambda: buf.read(1)[0], None)
    while buf.tell() < len(data):
        k = varint()
        if k % 8 == 0:
            v = varint()
        elif k % 8 == 2:
            n = varint()
            v = buf.read(n)
            if len(v) != n:
                raise ValueError('short field')
        else:
            raise ValueError(k)
        yield k >> 3, v

def many(msg, key):
    return [v for k,v in fields(msg) if k == key]

def check(actual, expected):
    if actual != expected:
        raise ValueError((actual, expected))

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1048576), b''):
            h.update(block)
    print(path, path.stat().st_size, h.hexdigest())
    return h.digest()

def extract(dest, full, start, size, info, ops):
    with full.open('rb') as f, dest.open('wb') as out:
        out.truncate(info[1])
        for op in ops:
            d = dict(fields(op))
            f.seek(start + d.get(2,0))
            raw = f.read(d.get(3,0))
            if d[1] in (6,7):
                continue
            data = {0:bytes,1:bz2.decompress,8:lzma.decompress}[d[1]](raw)
            pos = 0
            for ex in many(op,6):
                e = dict(fields(ex))
                out.seek(e[1]*size)
                n = e[2]*size
                chunk = data[pos:pos+n]
                if chunk.count(0) != n:
                    out.write(chunk)
                pos += n
            check(pos,len(data))
    check(digest(dest),info[2])
