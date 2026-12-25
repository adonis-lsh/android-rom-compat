"""Compare two disposable lab disks. Print only lifecycle tokens, never URL parameters."""
import os, re, subprocess as sp, sys, tempfile
from pathlib import Path
def snapshot(name):
    assert re.fullmatch(r'/dev/shm/resume-[0-9]+\.ext4', name)
    p=Path(name)
    assert not p.is_symlink() and p.stat().st_uid==os.getuid()
    if p.stat().st_nlink!=1: print('Live copy, provisional only')
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        t=d+'/disk'
        sp.run(['cp','--sparse=always',name,t],check=True)
        if sp.run(['e2fsck','-p',t],stdout=sp.DEVNULL).returncode not in (0,1):raise ValueError('filesystem')
        def fs(cmd):return sp.check_output(['debugfs','-R',cmd,t],stderr=sp.DEVNULL)
        data=fs('cat /media/0/Android/data/com.xiaomi.mico.romupdate/files/log/MicoRomUpdate.log')
        markers=[]
        for package in ('lab.x10.check','lab.x10.settings'):
            for file in ('boot-received','startActivity-returned'):
                stat=fs('stat /data/'+package+'/files/'+file)
                markers.append((package+' '+file,re.findall(rb'mtime:\s+([0-9a-fx:]+)',stat)))
        return data,markers
old,prior=snapshot(sys.argv[1])
new,after=snapshot(sys.argv[2])
if not old or not new.startswith(old):raise ValueError('Cannot establish continuity, log missing or rotated')
print('Prior bytes',len(old),'new bytes',len(new)-len(old))
for (file,mtime),(_,before) in zip(after,prior):
    print(file,'updated' if mtime and mtime!=before else 'no new marker')
tokens=rb'CheckUpdateActivity on(?:Create|Resume|Pause|Destroy|Stop|Start)|romUpdateServiceConnection.onServiceConnected|RomUpdateEngineCallback.onStatusUpdate, status = [0-9-]+|Network is not available|handleCheckUpdate|onProcessStartup|MSG_CHECK_UPDATE will be sent after [0-9]+ ms|MSG_[A-Z_]+|RomUpdateService: process startup|RemoteException|Network becomes available|checking rom update, retry = [0-9]+|null http response|check rom update, http response|ProtocolException: Unexpected status line: X10A OTA CONNECT accepted|ProtocolException|SSLPeerUnverifiedException|CertPathValidatorException|Trust anchor for certification path not found|SSLException|SocketException|httpResponseCode = [0-9]+|UnknownHostException|SocketTimeoutException|SSLHandshakeException|ConnectException: Failed to connect to api[.]miwifi[.]com/[0-9.]+:443|ConnectException|ECONNREFUSED|Connection refused|failed to connect to api[.]miwifi[.]com|ENETUNREACH|ETIMEDOUT|New version is available'
for event in re.findall(tokens,new[len(old):]):print(event.decode())
