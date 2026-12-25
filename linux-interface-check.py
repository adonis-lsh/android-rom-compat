"""Read-only evidence for standard Linux interfaces in the V39 sample."""
import pathlib,subprocess,re,xml.etree.ElementTree as ET
b=pathlib.Path('cache/st03')
for module,pattern in [('sprd-drm','drm_(?:atomic_helper_check|crtc_init_with_planes|dev_register|gem_prime_import|ioctl|universal_plane_init)'),('snd-soc-sprd-card','devm_snd_soc_register_card'),('gsl3670_ts','input_(?:event|register_device|set_abs_params)')]:
 p=b/'vendor_dlkm/lib/modules'/(module+'.ko')
 syms=subprocess.check_output(['readelf','-Ws',p],text=True)
 print(module,sorted(set(re.findall(r'\bUND\s+('+pattern+r')\b',syms))))
for section in ET.parse(b/'odm/etc/audio_pcm.xml').getroot():
 for pcm in section.findall('mm_normal'):print(section.tag,pcm.attrib)
print('Configured speaker controls', [x.get('name') for x in ET.parse(b/'odm/etc/audio_route.xml').findall('./devices/speaker/on/ctl')])
