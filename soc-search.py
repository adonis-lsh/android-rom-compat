import subprocess,urllib.parse,concurrent.futures
from pathlib import Path
from bs4 import BeautifulSoup
queries=['"MS-ST03" 晓星 T606','"晓星" "MS-ST03" 拆机','晓星学习机 MS-ST03 处理器','"MS-ST03" 展锐 T616','"MS-ST03" 刷机']
engines=['https://www.baidu.com/s?wd=','https://www.google.com/search?q=','https://www.bing.com/search?q=','https://html.duckduckgo.com/html/?q=','https://www.sogou.com/web?query=']
engines += ['https://m.baidu.com/s?word=','https://search.yahoo.com/search?p=','https://www.so.com/s?q=','https://search.bilibili.com/all?keyword=','https://www.douyin.com/search/','https://api.github.com/search/repositories?q=','https://www.google.com.hk/search?q=']
queries += ['MS-ST03','晓星平板 T606']
def run(pair):
 i,j=pair
 url=engines[i]+urllib.parse.quote(queries[j])
 f=Path('cache/soc')/f'{i}-{j}'
 if not f.exists():
  subprocess.run(['curl','-LsS','--max-time','18','-o',str(f),url])
 if not f.exists():return
 b=BeautifulSoup(f.read_bytes(),'html.parser')
 s=' '.join(b.stripped_strings)
 print(f.name,len(s),s[:115],flush=True)
 f.with_suffix('.txt').write_text(s+'\n'+'\n'.join(a.get_text(strip=True)[:90]+' '+a['href'][:300] for a in b.select('a[href]')))
if __name__=='__main__':
 Path('cache/soc').mkdir(exist_ok=True,parents=True)
 with concurrent.futures.ThreadPoolExecutor(8) as pool:list(pool.map(run,[(i,j) for i in range(len(engines)) for j in range(len(queries))]))
