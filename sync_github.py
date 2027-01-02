"""Synchronize public project text, release metadata and promotional images only."""
import json,re,hashlib,concurrent.futures,urllib.request
from pathlib import Path
from urllib.parse import urlparse,urljoin
from datetime import datetime,timezone
from bs4 import BeautifulSoup
OUT=Path(__file__).parent/'public';OWNER='spacefarergames'
HEADERS={'User-Agent':'Spacefarer-Website','Accept':'application/vnd.github+json'}
def read(url):return urllib.request.urlopen(urllib.request.Request(url,headers=HEADERS),timeout=18).read()
previous=json.loads((OUT/'github.json').read_text(encoding='utf-8')) if (OUT/'github.json').exists() else {}
previous_projects={p['name']:p for p in previous.get('projects',[])}
for endpoint,filename in [('users/spacefarergames/repos?per_page=100&sort=pushed','github-repos.json'),('users/spacefarergames/events/public?per_page=100','github-events.json')]:
    try:
        content=read('https://api.github.com/'+endpoint)
        if isinstance(json.loads(content),list):(OUT/filename).write_bytes(content)
    except Exception:pass
repos=json.loads((OUT/'github-repos.json').read_text(encoding='utf-8'))
media=json.loads((OUT/'catalog-project-media.json').read_text(encoding='utf-8'))
exclude={'RedTunic','jakejacksonauthor','ravensrestmassage','spacefarergames.github.io','spacefarer-games-website'}
names={'BOBRecomp':'B.O.B. Recomp','PockyRocky2Recomp':'Pocky & Rocky 2 Recomp','RedTunic':'Red Tunic','CV64-Recomp':'Castlevania 64 HD Recomp','Rayman264RecompHD':'Rayman 2 HD Recomp','AloneInTheDarkReHaunted':'Alone in the Dark: Re-Haunted','Goemon64Remastered':'Goemon 64 Remastered','AITD4HDPCRecomp':'Alone in the Dark: The New Nightmare','AloneInTheDarkJackIsBackAgain':'Alone in the Dark 2','MischiefMakersHDRecomp':'Mischief Makers HD Recomp','EcstaticaRecompiled':'Ecstatica Recompiled','Heretic2Remastered':'Heretic II Remastered','JerseyDevilRemaster':'Jersey Devil Remaster','silent-hill-recomp-remaster':'Silent Hill Recomp / Remaster','BanjoKazooieRemaster':'Banjo-Kazooie Remaster','FITD_REHAUNTED':'Alone in the Dark: Legacy Engine','RetroEngine':'RetroEngine','pcsx2_AITD4':'PCSX2: The New Nightmare'}
paths={'AloneInTheDarkReHaunted':'/aitdremaster/','Goemon64Remastered':'/goemon64remastered/','Heretic2Remastered':'/heretic2remastered/','JerseyDevilRemaster':'/jerseydevilremaster/','BanjoKazooieRemaster':'/banjo-kazooie-remake/','CV64-Recomp':'/castlevania-64-recomp-remaster/'}
tools={'RetroEngine','pcsx2_AITD4','FITD_REHAUNTED','cv64','duckstation','reshade','mkxp-z','IndieBox'}
def process(repo):
    name=repo['name'];branch=repo['default_branch'];base=f'https://raw.githubusercontent.com/{OWNER}/{name}/{branch}/'
    result={k:repo.get(k) for k in ['name','description','html_url','pushed_at','updated_at','stargazers_count','default_branch','fork','archived','language']}
    result.update({'title':names.get(name,name),'path':paths.get(name,'/retro/'+name.lower()+'/'),'category':'Tools' if name in tools else 'Remasters'})
    images=list(media.get(name,[]));readme=''
    for filename in ['README.md','readme.md','README.MD']:
        try:readme=read(base+filename).decode('utf-8',errors='replace');break
        except Exception:continue
    result['readme_url']=repo['html_url']+'#readme'
    for url in re.findall(r'!\[[^\]]*\]\(<?([^\s)>]+)',readme)+re.findall(r'<img[^>]+src=[\"\']([^\"\']+)',readme,re.I):
        if url.startswith('data:') or any(x in url for x in ['shields.io','badge','github-readme-stats']):continue
        url=urljoin(base,url)
        if '/blob/' in url and 'github.com/' in url:url=url.replace('github.com/','raw.githubusercontent.com/').replace('/blob/','/')
        images.append(url)
    result['source_images']=list(dict.fromkeys(images))
    # Parse only prose for the website. Never execute or mirror project source code.
    clean=re.sub(r'```[\s\S]*?```','',readme)
    clean=re.sub(r'<(?:audio|video|iframe)[\s\S]*?</(?:audio|video|iframe)>','',clean,flags=re.I)
    clean=re.sub(r'!\[[^\]]*\]\([^)]*\)','',clean)
    clean=BeautifulSoup(clean,'html.parser').get_text('\n',strip=True)
    paragraphs=[]
    for line in clean.split('\n'):
        line=line.strip()
        if not line or line.startswith(('|','<!--','[!','git clone','cmake ','https://')):continue
        line=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',line).replace('**','').replace('`','')
        if len(line)>30 or line.startswith('#'):
            paragraphs.append({'tag':'h2' if line.startswith('#') else 'p','text':line.lstrip('# ')})
    result['blocks']=paragraphs
    for endpoint,key,limit in [('commits?per_page=3','commits',3),('releases?per_page=5','releases',5)]:
        try:
            rows=json.loads(read(f'https://api.github.com/repos/{OWNER}/{name}/'+endpoint))
            if key=='commits':result[key]=[{'title':r['commit']['message'].split('\n')[0],'url':r['html_url'],'date':r['commit']['committer']['date'],'sha':r['sha']} for r in rows[:limit]]
            else:result[key]=[{'title':r['name'] or r['tag_name'],'tag':r['tag_name'],'url':r['html_url'],'date':r['published_at'] or r['created_at'],'body':r.get('body',''),'prerelease':r.get('prerelease',False),'assets':[{'name':a['name'],'url':a['browser_download_url'],'size':a['size'],'content_type':a['content_type']} for a in r.get('assets',[])]} for r in rows[:limit] if not r.get('draft')]
        except Exception:result[key]=previous_projects.get(name,{}).get(key,[])
    print('GITHUB PROJECT',name,len(result['source_images']),len(result.get('commits',[])),flush=True)
    return result
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:projects=list(ex.map(process,[r for r in repos if r['name'] not in exclude]))
allurls=set(u for p in projects for u in p['source_images'])
# Include all distinct published images used by the restored remaster pages.
pages=json.loads((OUT/'extra-pages.json').read_text(encoding='utf-8'))
oldpaths=set(paths.values())|{'/chasethexpress/','/kingsleysadventure/','/bakery/'}
for page in pages:
    if page['path'] in oldpaths:
        for u in page.get('images',[]):
            if not u or re.search(r'-\d+x\d+\.',u) or any(x in u.lower() for x in ['spacefarerlogo','retro-remasters-charity','dummy','button','badge']):continue
            allurls.add('https:'+u if u.startswith('//') else u)
def image(url):
    cached=previous.get('assets',{}).get(url)
    if cached and (OUT/cached).is_file():return url,cached
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Spacefarer-Website'}),timeout=14)
        typ=r.headers.get('Content-Type','').split(';')[0]
        if not typ.startswith('image/'):r.close();return url,None
        data=r.read();ext={'image/png':'png','image/jpeg':'jpg','image/webp':'webp','image/gif':'gif','image/svg+xml':'svg','image/bmp':'bmp'}.get(typ)
        if not ext:return url,None
        if ext=='svg' and re.search(rb'<(?:audio|video|script)\b',data,re.I):return url,None
        name='assets/github-'+hashlib.sha1(url.encode()).hexdigest()[:16]+'.'+ext
        (OUT/name).write_bytes(data);return url,name
    except Exception:return url,None
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:mapping=dict(ex.map(image,sorted(allurls)))
mapping={**previous.get('assets',{}),**mapping}
for p in projects:p['images']=[{'url':u,'local':mapping[u]} for u in p['source_images'] if mapping.get(u)]
events=json.loads((OUT/'github-events.json').read_text(encoding='utf-8'))
result={'owner':OWNER,'fetched_at':datetime.now(timezone.utc).isoformat(),'projects':projects,'events':events,'assets':mapping}
(OUT/'github.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
print('DONE GITHUB',len(projects),'projects',sum(bool(v) for v in mapping.values()),'images',flush=True)
