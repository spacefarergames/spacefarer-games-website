"""Build portable static pages for GitHub Pages or a custom domain. No packages required."""
import argparse, hashlib, html, json, re, shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--output',default='_site')
parser.add_argument('--base-path',default='')
parser.add_argument('--domain',default='spacefarergames.com')
args=parser.parse_args()
base=('/'+args.base_path.strip('/')).rstrip('/')
out=Path(args.output).resolve()
if out==ROOT or out==ROOT/'public' or out==out.parent:
    raise SystemExit('Choose a separate build directory, such as _site.')
out.mkdir(parents=True,exist_ok=True)
excluded={'official-assets.json','asset-manifest.json','github-repos.json','github-events.json','github-catalog-tree.json','catalog-project-media.json','catalog-snapshot.json','catalog-app.js'}
for source in (ROOT/'public').iterdir():
    if source.name in excluded:continue
    target=out/source.name
    if source.is_dir():shutil.copytree(source,target,dirs_exist_ok=True)
    else:shutil.copy2(source,target)

def version(name):return hashlib.sha256((out/name).read_bytes()).hexdigest()[:12]
app_output=out/'app.js'
app_output.write_text(re.sub(r"from '(\./(?:showcase-pages|steam-news|studio-news|upcoming-games)\.js)'",lambda m:"from '"+m[1]+'?v='+version(m[1][2:])+"'",app_output.read_text(encoding='utf-8')),encoding='utf-8')
app_output.write_text(re.sub(r"read\('(/[^']+\.json)'",lambda m:"read('"+m[1]+'?v='+version(m[1][1:])+"'",app_output.read_text(encoding='utf-8')),encoding='utf-8')
source=(ROOT/'public/index.html').read_text(encoding='utf-8')
source=re.sub(r'(href|src)="/(style\.css|showcase\.css|app\.js)"',lambda m:m[1]+'="/'+m[2]+'?v='+version(m[2])+'"',source)
source=re.sub(r'(<meta name="spacefarer-base" content=")[^"]*',r'\g<1>'+html.escape(base or '/',quote=True),source)
def scope(match):
    attribute,path=match.groups()
    return attribute+'="'+base+path+'"'
source=re.sub(r'\b(href|src)="(/[^"/][^"]*|/)"',scope,source)
def read(name):return json.loads((ROOT/'public'/name).read_text(encoding='utf-8'))
rows=read('extra-pages.json')
projects=read('github.json')['projects']
store=read('store.json')
routes={p['path']:{'title':p.get('title','Spacefarer'),'description':'Discover Spacefarer games, imaginative worlds and classic remasters.'} for p in rows}
for p in projects:routes[p['path']]={'title':p['title'],'description':p.get('description') or 'Explore the Spacefarer project, artwork, requirements and latest release.'}
app=(ROOT/'public/app.js').read_text(encoding='utf-8')
for title,path,appid in re.findall(r"\{title:'([^']+)',path:'([^']+)',id:(\d+)",app):
    routes[path]={'title':title,'description':store.get(appid,{}).get('short_description') or 'Explore the game, screenshots, system requirements and official storefronts.'}
routes.update({'/todds-tales/':{'title':'Todd’s Tales — Coming soon','description':'A little fox. A great big adventure. Explore Todd’s Tales, its gameplay trailer, screenshots and illustrated world.'},'/merlinborn/':{'title':'Merlinborn — Coming soon','description':'Discover Merlinborn, a new Spacefarer Games project. Coming soon.'},'/news/todds-tales-and-merlinborn-coming-soon/':{'title':'Todd’s Tales and Merlinborn are coming soon','description':'Two new Spacefarer projects are coming soon. Explore Todd’s Tales and discover Merlinborn.'},'/news/official-statement-software-quality/':{'title':'Official Statement Regarding Quality of Our Software','description':'Spacefarer Games official statement on intellectual property, software quality, vendor review and ongoing player support.'},'/game-updates/':{'title':'Game updates & patches','description':'Official Steam news, patch notes and release announcements for Spacefarer games.'},'/':{'title':'Worlds worth getting lost in','description':'Independent games, imaginative worlds and classics reimagined. Discover Spacefarer Games.'},'/updates/':{'title':'Latest development updates','description':'Follow Spacefarer releases, project milestones and the latest public development changes.'},'/vcard/':{'title':'Our studio','description':'Meet Jake Jackson and Spacefarer: a UK studio creating imaginative games and restoring classics.'},'/our-studio/':{'title':'Our studio','description':'Meet the people and characters behind Spacefarer Games.'}})
for path,meta in routes.items():
    if not path.startswith('/') or '..' in Path(path).parts:raise ValueError('Invalid route '+path)
    page=re.sub(r'<title>.*?</title>','<title>'+html.escape(meta['title'])+' — Spacefarer Games</title>',source)
    page=re.sub(r'(<meta name="description" content=")[^"]*',r'\g<1>'+html.escape(meta['description'],quote=True),page)
    page=page.replace('</head>','<link rel="canonical" href="https://'+html.escape(args.domain,quote=True)+html.escape(path,quote=True)+'"></head>')
    target=out/path.lstrip('/')/'index.html'
    target.parent.mkdir(parents=True,exist_ok=True);target.write_text(page,encoding='utf-8')
(out/'404.html').write_text(source,encoding='utf-8')
(out/'.nojekyll').write_text('',encoding='utf-8')
(out/'CNAME').write_text(args.domain+'\n',encoding='utf-8')
(out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://'+args.domain+'/sitemap.xml\n',encoding='utf-8')
today=datetime.now(timezone.utc).date().isoformat()
sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://'+html.escape(args.domain+path)+'</loc><lastmod>'+today+'</lastmod></url>' for path in sorted(routes))+'</urlset>'
(out/'sitemap.xml').write_text(sitemap,encoding='utf-8')
print(f'Built {len(routes)} pages in {out} (base path: {base or "/"})')
