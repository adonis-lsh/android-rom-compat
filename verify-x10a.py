"""Read-only verification of X10A CrAU v2 files against the 2.11.3 baseline public key."""
import argparse, hashlib, io, struct, subprocess as sp, tempfile, zipfile
from pathlib import Path
from payload_io import fields, many

PIN='14b8d4440a38301fa3af085bf243728f1cacee27f19b01d0eaf9ec532b3b36d1'

def require(ok, why):
    if not ok:raise ValueError(why)

def verify(key, data, digest, kind):
    records=many(data,1)
    require(len(records)==1, 'expected a single baseline RSA signature')
    sig=dict(fields(records[0]))[2]
    require(isinstance(sig,bytes) and len(sig)==256,'unsupported signature')
    path=key.with_suffix('.sig')
    path.write_bytes(sig)
    result=sp.run(['openssl','pkeyutl','-verify','-pubin','-inkey',key,
                   '-sigfile',path,'-pkeyopt','digest:sha256'],input=digest,stdout=sp.PIPE)
    require(result.returncode==0,kind+' signature verification failed')
    print(kind,'signature verified')

def run(payload, system):
    with tempfile.TemporaryDirectory() as folder, payload.open('rb') as f:
        key=Path(folder)/'public.pem'
        key.write_bytes(sp.check_output(['debugfs','-R','cat /system/etc/update_engine/update-payload-key.pub.pem',system],stderr=sp.DEVNULL))
        der=sp.check_output(['openssl','pkey','-pubin','-in',key,'-outform','DER'])
        require(hashlib.sha256(der).hexdigest()==PIN,'unexpected baseline key')
        print('Baseline SPKI SHA-256',PIN)
        raw=sp.check_output(['debugfs','-R','cat /system/etc/security/otacerts.zip',system],stderr=sp.DEVNULL)
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            cert=archive.read('releasekey.x509.pem')
        pub=sp.check_output(['openssl','x509','-pubkey','-noout'],input=cert)
        require(sp.check_output(['openssl','pkey','-pubin','-outform','DER'],input=pub)==der,
                'baseline OTA certificate does not match update_engine key')
        print('Baseline OTA certificate SPKI matches update_engine key')
        header=f.read(24)
        magic,version,n,s=struct.unpack('>4sQQI',header)
        require((magic,version)==(b'CrAU',2) and 0<n<=32*1024**2 and 0<s<=65536,'unsupported header')
        manifest=f.read(n)
        signed=hashlib.sha256(header+manifest)
        whole=signed.copy()
        metadata_sig=f.read(s)
        verify(key,metadata_sig,signed.digest(),'Metadata')
        whole.update(metadata_sig)
        m=dict(fields(manifest))
        left,end=m[4],m[5]
        require(0<end<=65536 and f.tell()+left+end==payload.stat().st_size,'unexpected file size')
        while left:
            block=f.read(min(left,4*1024**2))
            require(block,'short data')
            signed.update(block)
            whole.update(block)
            left-=len(block)
        trailer=f.read(end)
        require(len(trailer)==end and not f.read(1),'unexpected trailer')
        verify(key,trailer,signed.digest(),'Payload')
        whole.update(trailer)
        print('File SHA-256',whole.hexdigest())
        parts=many(manifest,13)
        require(parts and m.get(12,0)==0,'not a full payload')
        seen=set()
        for part in parts:
            values=dict(fields(part))
            name=values[1].decode('ascii')
            require(name not in seen and 6 not in values,'duplicate or source-dependent partition')
            seen.add(name)
            ops=many(part,8)
            kinds={dict(fields(op))[1] for op in ops}
            require(ops and kinds<={0,1,6,7,8},'unsupported or source-dependent operations')
            print(name,len(ops),sorted(kinds))
        require('system' in seen,'no system partition')
        print('Full replacement manifest confirmed. Version and deployment eligibility require separate evidence.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('payload',type=Path)
    cli.add_argument('--baseline-system',type=Path,default=Path('cache/x10a/system.img'))
    a=cli.parse_args()
    run(a.payload,a.baseline_system)
