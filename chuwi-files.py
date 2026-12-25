import json,glob,re,subprocess
from pathlib import Path
from bs4 import BeautifulSoup
seen=set()
for p in [{'topic_id':50465,'post_number':2,'blurb':'https://www.mediafire.com/file/eg2q6lsqbrn7koo/5840_chiwei_Hi10_XPro_ums9230_6h10_Natv_k515__t30_full_20240621.zip/file'}]+json.load(open(glob.glob('cache/chuwi/*%3D6H10')[0]))['posts']:
    match=re.search(r'https://www.mediafire.com/[^ ]+?\.zip/file',p['blurb'])
    if not match or match[0] in seen:continue
    link=match[0]
    seen.add(link)
    print(f"https://forum.chuwi.com/t/{p['topic_id']}/{p['post_number']}",link,flush=True)
    name=Path('cache/chuwi')/link.split('/')[-2]
    page=name.with_suffix('.html')
    if not page.exists():
        subprocess.run(['curl','-sSL','--max-time','25','--max-filesize','3000000',link,'-o',page])
    if not page.exists():continue
    b=BeautifulSoup(page.read_bytes(),'html.parser')
    print(b.title.get_text()[:120] if b.title else 'no title',flush=True)
    a=b.select_one('a#downloadButton[href]')
    if a and a['href'].startswith('https://'):
        print(a.get_text(strip=True)[:70],flush=True)
        subprocess.run(['curl','-sSL','--max-time','25','--max-filesize','1048576','--range','-65536',a['href'],'-o',name.with_suffix('.tail'),'-w','http=%{http_code} bytes=%{size_download}\n'])
