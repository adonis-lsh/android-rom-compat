"""Read only release-field presence on stopped, synthetic X10A lab disks."""
import os, re, subprocess as sp, tempfile, xml.etree.ElementTree as ET
from pathlib import Path
package='com.xiaomi.mico.romupdate'
for label in ('ethernet','replay','later'):
    log=Path('logs/noir-avd-'+label+'.txt').read_text()
    path=Path(re.search(r'^Isolated AVD volume (/dev/shm/resume-\d+\.ext4) ',log,re.M)[1])
    if not (path.is_file() and not path.is_symlink() and path.stat().st_uid==os.getuid()
            and path.stat().st_nlink==1):raise ValueError('Expected stopped lab volume')
    with tempfile.TemporaryDirectory(dir='/dev/shm') as temp:
        copy=temp+'/data'
        sp.run(['cp','--sparse=always',path,copy],check=True)
        if sp.run(['e2fsck','-p',copy],stdout=sp.DEVNULL).returncode not in (0,1):
            raise ValueError('Unable to replay filesystem journal')
        def read(cmd):
            return sp.check_output(['debugfs','-R',cmd,copy],stderr=sp.DEVNULL)
        pref='/data/'+package+'/shared_prefs'
        if (package+'_preferences.xml').encode() not in read('ls -p '+pref):
            print(label,'default preferences unavailable')
            continue
        root=ET.fromstring(read('cat '+pref+'/'+package+'_preferences.xml'))
        print(label,'default preferences successfully parsed')
        for field in ('NewVersionName','NewVersionUrl','PayloadSize','PayloadMetaData'):
            node=root.find("./*[@name='%s']"%field)
            if node is None:
                print(field,'missing')
                continue
            value=node.get('value',node.text or '').strip()
            present=int(value)>0 if field=='PayloadSize' else bool(value)
            print(field,'set' if present else 'empty or zero')
