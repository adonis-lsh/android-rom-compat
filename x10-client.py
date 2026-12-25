"""Open only the original X10A check screen on one authorized ADB device."""
from pathlib import Path
import shutil, subprocess, sys, time, re
import xml.etree.ElementTree as ET

def main():
    adb=shutil.which('adb') or str(Path('cache/platform-tools/adb').resolve())
    def call(*args):
        return subprocess.check_output([adb,*args],timeout=25,text=True).strip()
    def prop(key):
        return call('shell','getprop',key)
    states=[l.split()[1] for l in call('devices').splitlines()[1:] if len(l.split())>=2]
    if states!=['device']:
        sys.exit('Need exactly one authorized X10A. Connected entries: '+str(len(states)))
    if prop('ro.product.model').lower()!='x10a' or prop('ro.product.device')!='mico_x10a':
        sys.exit('Not an X10A. Stopped.')
    print('Installed firmware',prop('ro.mi.sw_ver'),prop('ro.mi.sw_channel'),'SDK',prop('ro.build.version.sdk'))
    if prop('sys.boot_completed')!='1':
        sys.exit('Android boot incomplete.')
    package='com.xiaomi.mico.romupdate'
    result=call('shell','am','start','-W','-n',package+'/.CheckUpdateActivity')
    if 'Status: ok' not in result:
        sys.exit('Could not open check screen.')
    print('Check screen opened. May display cached information.')
    time.sleep(8)
    xml=call('exec-out','uiautomator','dump','/dev/tty')
    if '<hierarchy' not in xml or '</hierarchy>' not in xml:
        sys.exit('No screen information.')
    tree=ET.fromstring(xml[xml.index('<hierarchy'):xml.index('</hierarchy>')+12])
    versions=set()
    for node in tree.iter('node'):
        if node.get('package')==package:
            versions.update(re.findall(r'(?<![.0-9])\d+\.\d+\.\d+(?![.0-9])',node.get('text','')))
    print('Version strings on updater screen only:',sorted(versions))
if __name__=='__main__':
    main()
