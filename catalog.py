import subprocess,json,urllib.parse
for q in ['"X10A" "固件"','"X10A" "ota"','"X10A" "mico"','"家庭屏" "rom"']:
 for kind in ['repositories','issues']:
  u='https://api.github.com/search/'+kind+'?q='+urllib.parse.quote(q+(' is:issue' if kind=='issues' else ' in:readme'))
  data=subprocess.check_output(['curl','-sSL',u])
  try:j=json.loads(data)
  except ValueError:print(u,data[:60]);continue
  print(u,j.get('total_count',j.get('message')))
  for a in j.get('items',[])[:10]:print(a['html_url'],a.get('title','')[:65])
