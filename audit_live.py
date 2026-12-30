"""Audit the published site without downloading game binaries."""
import concurrent.futures, json, os, time, urllib.request, urllib.error
from pathlib import Path
from urllib.parse import urlparse, urljoin
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

BASE=os.environ.get('AUDIT_BASE','https://spacefarergames.com')
OUT=Path('audit-results'); OUT.mkdir(exist_ok=True)
def fetch(url):
    try:
        req=urllib.request.Request(url,method='HEAD',headers={'User-Agent':'Spacefarer-site-quality-check/1.0'})
        with urllib.request.urlopen(req,timeout=25) as r:return {'url':url,'status':r.status,'final':r.url}
    except urllib.error.HTTPError as e:return {'url':url,'status':e.code}
    except Exception as e:return {'url':url,'error':str(e)}
with urllib.request.urlopen(BASE+'/sitemap.xml') as r:
    routes=[urlparse(e.text).path for e in ET.fromstring(r.read()).iter() if e.tag.endswith('}loc')]
report={'routes':routes,'pages':[],'errors':[]}; links=set(); assets=set()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=str(Path.home()/'AppData/Local/ms-playwright/chromium-1260/chrome-win64/chrome.exe'),headless=True)
    for width,height in ([(390,844)] if os.environ.get('AUDIT_MOBILE_ONLY') else [(1440,1000),(390,844)]):
        context=browser.new_context(viewport={'width':width,'height':height},is_mobile=width<500,has_touch=width<500)
        page=context.new_page(); page.on('pageerror',lambda e:report['errors'].append(str(e)))
        # Keep this audit repeatable while preserving the site's dated fallback feed.
        page.route('https://api.github.com/**',lambda route:route.abort())
        for i,path in enumerate(routes):
            response=page.goto(BASE+path,wait_until='networkidle',timeout=45000)
            try:page.locator('#app h1').first.wait_for(state='attached',timeout=20000)
            except Exception:
                report['errors'].append({'path':path,'width':width,'body':page.locator('body').inner_text()[:1000]})
                page.reload(wait_until='networkidle');page.locator('#app h1').first.wait_for(state='attached',timeout=20000)
            page.locator('img').evaluate_all('(es)=>es.forEach(e=>e.loading="eager")')
            page.wait_for_function('Array.from(document.images).every(i=>i.complete)',timeout=30000)
            state=page.evaluate('''()=>({title:document.title,h1:document.querySelector('#app h1')?.textContent,overflow:document.documentElement.scrollWidth>innerWidth,broken:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),links:[...document.querySelectorAll('a[href]')].map(a=>a.href),assets:[...document.images].map(i=>i.src),missingAnchors:[...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!document.getElementById(decodeURIComponent(h.slice(1))))})''')
            links.update(state.pop('links'));assets.update(state.pop('assets'))
            report['pages'].append({'path':path,'width':width,'status':response.status,**state})
            (OUT/'checkpoint.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            if path in ['/','/vcard/','/parallax-home-2/','/castlevania-64-recomp-remaster/','/bakery/']:
                page.locator('.reveal').evaluate_all('(es)=>es.forEach(e=>e.classList.add("visible"))')
                page.screenshot(path=str(OUT/(str(width)+'-'+(path.strip('/').replace('/','-') or 'home')+'.png')),full_page=True)
            print(width,i+1,len(routes),path,flush=True)
        context.close()
    browser.close()
internal={u.split('#')[0] for u in links|assets if urlparse(u).netloc==urlparse(BASE).netloc}
external={u.split('#')[0] for u in links if u.startswith('https://') and urlparse(u).netloc!=urlparse(BASE).netloc}
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
    report['internal']=list(pool.map(fetch,sorted(internal)))
    report['external']=list(pool.map(fetch,sorted(external)))
(OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'pages':len(report['pages']),'issues':[x for x in report['pages'] if x['status']!=200 or x['overflow'] or x['broken'] or x['missingAnchors']],'js_errors':report['errors'],'bad_internal':[x for x in report['internal'] if x.get('status')!=200],'external_failures':[x for x in report['external'] if x.get('status',999)>=400]},indent=2))
