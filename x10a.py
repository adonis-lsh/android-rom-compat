"""Read public X10A records and compare local build properties without running device code."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

cache = Path('cache/x10a')
cache.mkdir(parents=True, exist_ok=True)
def read(path):
    data = path.read_bytes()
    print(path, len(data), 'sha256', hashlib.sha256(data).hexdigest())
    return data.decode()

def fetch(name, url):
    print(url)
    path = cache / name
    if not path.exists():
        data = subprocess.check_output(['curl', '-fsSL', '--max-time', '45', url])
        path.write_bytes(data)
    return read(path)

raw = 'https://raw.githubusercontent.com/'
model = 'xiaomi.wifispeaker.x10a'
config = fetch('camera_extra_info.yaml', raw + 'XiaoMi/xiaomi-miloco/e719627eab66b7701169ed65494c06a2a0d93c30/backend/miot/src/miot/configs/camera_extra_info.yaml')
print(model, config.split('    '+model+':', 1)[1].splitlines()[1:4])
base = 'https://miot-spec.org/miot-spec-v2/'
registry = json.loads(fetch('miot-spec.org', base+'instances?status=all'))
for entry in registry['instances']:
    if entry['model'] != model or entry['status'] != 'released':
        continue
    print(entry)
    data = fetch(str(entry['version'])+'.json', base+'instance?type='+entry['type'])
    spec = json.loads(data)
    if spec['type'] != entry['type']:
        raise ValueError('wrong spec')
    print('HTTP(S) URL count', len(re.findall('https?://', data)))
    for service in spec['services']:
        print(service['iid'], service['description'])
        for prop in service.get('properties', []):
            if ':firmware-revision:' in prop['type']:
                print('SIID', service['iid'], 'PIID', prop['iid'], prop)

app = raw+'OpenMico/MicoLauncher/69a3f12870e97beda780f56b660eec6b3a3d3cc3/app/src/main/'
hardware = fetch('Hardware.java', app+'java/com/xiaomi/mico/common/Hardware.java')
for line in hardware.splitlines():
    if 'mico_x10a' in line:
        print(line.strip())
manifest = ET.fromstring(fetch('manifest.xml', app+'AndroidManifest.xml'))
def attrs(node):
    return {k.split('}')[-1]: v for k, v in node.attrib.items()}
print(attrs(manifest), attrs(manifest.find('uses-sdk')))
for node in manifest.findall('uses-permission') + manifest.findall('application/uses-library'):
    if node.tag == 'uses-library' or attrs(node)['name'] in ('android.permission.REBOOT', 'android.permission.WRITE_SECURE_SETTINGS'):
        print(node.tag, attrs(node))
for path in sys.argv[1:]:
    for line in read(Path(path)).splitlines():
        if re.match(r'ro\.(product\.(\w+\.)?(device|name|model)|([a-z_]+\.)?build.version.(sdk|release)|vndk.version)=', line):
            print(line)
