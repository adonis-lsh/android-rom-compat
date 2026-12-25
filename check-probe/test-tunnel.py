"""Transport check with stdout and stderr merged, as in QEMU. No OTA request or identifiers."""
from pathlib import Path
import socket, subprocess as sp, ssl, tempfile
from contextlib import contextmanager
@contextmanager
def tunnel():
    a,b=socket.socketpair()
    with sp.Popen(['python3','check-probe/ota-tunnel.py'],stdin=b,stdout=b,stderr=b) as p:
        b.close()
        with a:
            a.settimeout(20)
            yield a
        p.wait(timeout=20)
def connect(s,domain):
    s.sendall(f'CONNECT {domain}:443 HTTP/1.1\r\nHost: {domain}:443\r\n\r\n'.encode())
    data=bytearray()
    while not data.endswith(b'\r\n\r\n'):
        part=s.recv(1)
        if not part or len(data)>2048:raise ValueError('Invalid response')
        data.extend(part)
    return data.split(b'\r\n')[0]
with tunnel() as s:
    assert connect(s,'example.invalid')==b'HTTP/1.1 403 Forbidden'
    print('Non-OTA host rejected')
with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
    sp.run(['debugfs','-R',f'rdump /system/etc/security/cacerts {d}','cache/x10a/system.img'],check=True,stderr=sp.DEVNULL)
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    print('Preloaded CA count',ctx.cert_store_stats()['x509_ca'])
    initial=ctx.cert_store_stats()['x509_ca']
    for cert in Path(d,'cacerts').glob('*'):ctx.load_verify_locations(cafile=str(cert))
    print('X10A roots added',ctx.cert_store_stats()['x509_ca']-initial)
    with tunnel() as s:
        host='api.miwifi.com'
        assert connect(s,host)==b'HTTP/1.1 200 Connection Established'
        print('Valid HTTP CONNECT response with stderr merged')
        try:
            with ctx.wrap_socket(s,server_hostname=host) as client:print('TLS verified',client.version())
        except ssl.SSLCertVerificationError as exc:
            print('TLS verification rejected',exc.verify_code,exc.verify_message)
