"""Reproduce selected OTA control-flow observations. No update service requests."""
from pathlib import Path
from subprocess import run, check_output
from hashlib import sha256
import re, struct, base64
from payload_io import fields, many, check, digest

root=Path("cache/x10a").resolve()
def verify(path, expected):
    check(digest(path).hex(),expected)

apk=root/'update.apk'
if not apk.exists():
    run(['debugfs','-R',f'dump /system/priv-app/MicoRomUpdate/MicoRomUpdate.apk {apk}',root/'system.img'],check=True)
verify(apk,'b1fa13f30b635f90d84e77d6b183a7aa99a705bb5635ee7969ce112b892fb714')
for line in check_output(['debugfs','-R','cat /build.prop',root/'vendor.img'],text=True).splitlines():
    if line.startswith(('ro.mi.sw_channel=', 'ro.mi.sw_ver=')):
        print(line)
jadx=root/'jadx.zip'
if not jadx.exists():
    run(['curl','-fsSL','https://github.com/skylot/jadx/releases/download/v1.5.1/jadx-1.5.1.zip','-o',jadx],check=True)
verify(jadx,'12fd966431903b8e15c36e5007f19343475be7d8f2a55f082e7a929eeabc937e')
src=root/'decoded/sources/com/xiaomi/mico/romupdate'
if not (src/'RomUpdateService.java').exists():
    run(['unzip','-qo','jadx.zip','lib/*','bin/jadx'],cwd=root,check=True)
    run(['bash','bin/jadx','-j','2','--no-res','-d','decoded','update.apk'],cwd=root,check=True,stdout=None)
for cls, terms in {
'CheckUpdateActivity':['.romUpdateService.checkUpdate();','RomUpdateActivity.class'],
'RomUpdateActivity':['.romUpdateService.performUpdate();'],
'CheckResponse':['@SerializedName("upgradeInfo")','@SerializedName("toVersion")'],
'RomUpdateService':['REASON_BOOT_COMPLETED, 180000L','REASON_PERIODIC_CHECK, 14400000L','if (!Utils.isNetworkAvailable())','this.newVersionUrl = checkResponse.data.updateInfo.link','getPayloadMetadata(checkResponse.data.updateInfo.otherParam)','this.updateEngine.applyPayload(', 'if (i == 20)', 'handleDownloadError(RomUpdateService.REASON_FULL_UPRATE)', 'linkedHashMap.put(Constants.OtaPackageType, valueOf2)', 'sendPerformUpdateMessage(REASON_FULL_UPRATE','sendRebootMessage(0L)']
}.items():
    lines=(src/(cls+'.java')).read_text().splitlines()
    for term in terms:
        hits=[i for i,line in enumerate(lines,1) if term in line]
        if not hits: raise ValueError(term)
        print(cls,hits,term)
url='https://cdn.cnbj1.fds.api.mi-img.com/xiaoqiang/rom/x10a/payload_2.11.3_0a62c.bin'
print(url)
sample=check_output(['curl','-fsSL','--max-time','45','--max-filesize','200001','-r','0-200000',url])
with (root/'payload.bin').open('rb') as f:
    check(sample,f.read(200001))
magic,version,n,sig=struct.unpack('>4sQQI',sample[:24])
check((magic,version),(b'CrAU',2))
print('Anonymous CDN sample matches local payload',len(sample))
print('Calculated METADATA_SIZE',24+n,'METADATA_HASH',base64.b64encode(sha256(sample[:24+n]).digest()).decode())
for raw in many(sample[24:24+n],13):
    p=dict(fields(raw))
    ops=many(raw,8)
    kinds={dict(fields(op))[1] for op in ops}
    print(p[1].decode(),len(ops),sorted(kinds),'old_partition_info',6 in p)
    if 6 in p or not ops or kinds-{0,1,8}: raise ValueError('outside supported full payload subset')
print('All listed partitions use only replacement operations')
