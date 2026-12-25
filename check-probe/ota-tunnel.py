"""QEMU stdio guestfwd. Only Xiaomi's OTA endpoint, via the existing Cloud proxy.
No access to plaintext requests, no TLS termination, no CA changes.
"""
import os,select,socket,sys,time
from urllib.parse import urlsplit
def header(read):
    msg=bytearray()
    while len(msg)<8192:
        c=read(1)
        if not c:break
        msg.extend(c)
        if msg.endswith(b'\r\n\r\n'):return msg.split(b'\r\n')[0]
    return b''
def note(event):
    # QEMU guestfwd attaches stderr to the same stream as stdout.
    # Only fixed diagnostics, never destination, payload or request headers.
    try:
        fd=os.open("cache/ota-events.txt",os.O_WRONLY|os.O_CREAT|os.O_APPEND|os.O_NOFOLLOW,0o600)
        try:os.write(fd,("%d %s\n"%(time.time(),event)).encode())
        finally:os.close(fd)
    except OSError:pass
def main():
    proxy=urlsplit(os.environ['HTTPS_PROXY'])
    if proxy.scheme!='http' or proxy.username or not proxy.hostname:return
    if not select.select([0],[],[],10)[0]:return
    if header(lambda n:os.read(0,n)).split() not in ([b'CONNECT',b'api.miwifi.com:443',v] for v in (b'HTTP/1.0',b'HTTP/1.1')):
        os.write(1,b'HTTP/1.1 403 Forbidden\r\nConnection: close\r\n\r\n')
        return
    note('OTA CONNECT accepted')
    with socket.create_connection((proxy.hostname,proxy.port or 80),timeout=12) as sock:
        sock.sendall(b'CONNECT api.miwifi.com:443 HTTP/1.1\r\nHost: api.miwifi.com:443\r\n\r\n')
        if header(sock.recv).split()[1:2]!=[b'200']:return
        note('OTA upstream connected')
        os.write(1,b'HTTP/1.1 200 Connection Established\r\n\r\n')
        end=time.monotonic()+60
        while time.monotonic()<end:
            ready=select.select([0,sock],[],[],12)[0]
            if not ready:break
            for src in ready:
                if src==0:
                    buf=os.read(0,16384)
                    if not buf:return
                    sock.sendall(buf)
                else:
                    buf=sock.recv(16384)
                    if not buf:return
                    while buf:buf=buf[os.write(1,buf):]
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError) as ex:note('OTA transport '+type(ex).__name__)
