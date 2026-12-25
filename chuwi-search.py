from pathlib import Path
import json,subprocess,urllib.parse as url,time,re
root=Path('cache/chuwi')
root.mkdir(parents=True,exist_ok=True)
def get(link):
    file=root/url.quote(link,safe='')
    if not file.exists():
        time.sleep(1.1)
        res=subprocess.run(['curl','-fsSL','--max-time','18',link],capture_output=True)
        if res.returncode:
            print(link,res.stderr.decode().strip()[:90],flush=True)
            return {}
        file.write_bytes(res.stdout)
    return json.loads(file.read_bytes())
if __name__=='__main__':
 for q in ['Hi10_XPro_Pad','ums9230_6h10','Hi10 XPro','chuwi T606','ums9230 kernel','chuwi hi10 android','chuwi unisoc','Hi10XPro']:
    data=get('https://api.github.com/search/repositories?q='+url.quote(q))
    print('GitHub',q,data.get('total_count'),[x['full_name'] for x in data.get('items',[])][:12],flush=True)
 for q in ['20240516','Hi10 XPro GSI','Hi10 XPro kernel','Hi10 XPro lineageos','Hi10 XPro 2024 firmware','6H10','Hi10 XPro Android 13']:
    data=get('https://forum.chuwi.com/search.json?q='+url.quote(q))
    print('CHUWI',q,[(t['id'],t['title'][:45]) for t in data.get('topics',[])[:7]],flush=True)
if __name__=='__main__':
 for topic in [55159,57030,53161,56977,53682,47702,50465]:
    data=get(f'https://forum.chuwi.com/t/{topic}.json')
    for post in data.get('post_stream',{}).get('posts',[]):
        for h in set(re.findall(r'href="(https?://[^"]+)"',post['cooked'])):
            if 'mediafire' in h or 'drive.google' in h or 'download.chuwi' in h:
                print(topic,post['post_number'],post.get('staff'),url.unquote(h)[:180],flush=True)
