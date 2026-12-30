"""Recover still-available original graphics from the studio's official Steam listings.
Only images and text are requested. No audio, trailers or game files are fetched.
"""
import json, concurrent.futures, urllib.request
from pathlib import Path
OUT=Path(__file__).parent/'public'
IDS=[3241020,3711610,3588260,2744390,3189010,1981700,2448460,1730630,4440400,1849870,1870210,2630310,2818020,2011650,2695850,2694460,1919850,2333470,2249960]
def get(i):
    try:
        d=json.load(urllib.request.urlopen(f'https://store.steampowered.com/api/appdetails?appids={i}&l=english',timeout=20))[str(i)]
        if not d.get('success'): return str(i),{}
        d=d['data'];result={k:d.get(k) for k in ['name','short_description','detailed_description','genres','developers','publishers','release_date','pc_requirements','mac_requirements','linux_requirements','platforms','price_overview','is_free','support_info','website']}
        result['images']=[]
        sources=[d.get('header_image'),d.get('capsule_imagev5'),d.get('background_raw')]+[s['path_full'] for s in d.get('screenshots',[])[:6]]
        header=d.get('header_image','')
        for filename in ['library_600x900.jpg','library_hero.jpg']:
            sources.insert(0,header.rsplit('/',1)[0]+'/'+filename)
        for index,u in enumerate(sources):
            if not u: continue
            try:
                name=f'store-{i}-{index}.jpg';b=urllib.request.urlopen(u,timeout=12).read()
                if b[:2]==b'\xff\xd8' or b[:4]==b'\x89PNG':
                    (OUT/'assets'/name).write_bytes(b)
                    result['images'].append({'url':u,'local':'assets/'+name})
            except Exception:pass
        print('STORE',i,d['name'],len(result['images']),flush=True)
        return str(i),result
    except Exception as e:print('STORE FAILED',i,str(e),flush=True);return str(i),{}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex: results=dict(ex.map(get,IDS))
(OUT/'store.json').write_text(json.dumps(results,ensure_ascii=False),encoding='utf-8')
