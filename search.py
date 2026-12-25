import subprocess,urllib.parse,json,concurrent.futures
from bs4 import BeautifulSoup
def run(x):
 u,q=x
 url=u+urllib.parse.quote(q)
 r=subprocess.run(['curl','-LsS','--max-time','25','-w','%{http_code}',url],capture_output=True)
 data=r.stdout[:-3]
 try:
  if 'api.github' in url:
   j=json.loads(data);s=str([(i['full_name'],i.get('description')) for i in j['items'][:10]])
  else:
   b=BeautifulSoup(data,'html.parser')
   s=' '.join(b.stripped_strings)[:1800]+' '+str([a['href'] for a in b.select('a[href]') if 'ota' in a['href'].lower()][:5])
 except Exception as e:s=str(e)+str(data[:100])
 return url+' '+str(r.stdout[-3:])+'\n'+s
with concurrent.futures.ThreadPoolExecutor(8) as pool:
 for s in pool.map(run,[(u,q) for u in ['https://www.baidu.com/s?wd=','https://www.bing.com/search?q=','https://www.google.com/search?q=','https://html.duckduckgo.com/html/?q=','https://api.github.com/search/repositories?q='] for q in ['小米智能家庭屏10 X10A 固件','小爱音箱 OTA','X10A xiaomi','小米家庭屏 刷机']]):print(s,flush=True)
