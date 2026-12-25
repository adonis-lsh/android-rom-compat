import json,hashlib,subprocess,sys
for x in json.load(open('cache/'+sys.argv[1]+'.json'))['assets']:
 if x['name']==sys.argv[2]:
  f='cache/'+x['name']
  subprocess.run(['curl','--retry','2','-fLsS',x['browser_download_url'],'-o',f],check=True)
  with open(f,'rb') as h: digest=hashlib.file_digest(h,'sha256').hexdigest()
  assert x['digest']=='sha256:'+digest
  print(f,digest,flush=True)
