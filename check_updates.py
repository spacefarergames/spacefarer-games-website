from pathlib import Path
import json
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE='http://localhost:5173'
CHROME=Path.home()/'AppData/Local/ms-playwright/chromium-1260/chrome-win64/chrome.exe'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=str(CHROME),headless=True)
    context=browser.new_context(viewport={'width':1440,'height':1000})
    tab=context.new_page()
    errors=[]
    tab.on('pageerror',lambda error:errors.append(str(error)))
    event={'type':'ReleaseEvent','repo':{'name':'spacefarergames/CV64-Recomp'},'created_at':'2026-12-30T23:00:00Z','payload':{'release':{'name':'Browser test release','tag_name':'test','html_url':'https://github.com/spacefarergames/CV64-Recomp/releases/tag/browser-test','published_at':'2026-12-30T23:00:00Z','prerelease':False}}}
    tab.route('https://api.github.com/users/spacefarergames/events/public*',lambda route:route.fulfill(json=[event]))
    tab.goto(BASE+'/bakery/',wait_until='networkidle')
    assert tab.locator('.remaster-card').count()==23
    assert tab.locator('.retro-identity').evaluate('(image)=>image.width')<=100
    tab.get_by_role('button',name='Tools',exact=True).click()
    assert tab.locator('.remaster-card').count()==8
    tab.get_by_role('button',name='Remasters',exact=True).click()
    assert tab.locator('.remaster-card').count()==13
    tab.get_by_role('searchbox').fill('Heretic')
    assert tab.locator('.remaster-card').count()==1
    tab.locator('.remaster-card').click()
    assert tab.locator('#app h1').text_content()=='Heretic II Remastered'
    assert tab.locator('.gallery img').count()>=3
    assert tab.get_by_role('link',name='Project on GitHub').count()==1
    tab.goto(BASE+'/updates/',wait_until='networkidle')
    tab.get_by_role('button',name='Refresh updates').click()
    tab.locator('.activity-title').filter(has_text='Browser test release').wait_for()
    tab.get_by_role('button',name='Releases',exact=True).click()
    assert tab.locator('.activity-item').count()>0
    assert all('release' in label.lower() for label in tab.locator('.activity-date span').all_text_contents())
    tab.get_by_role('button',name='Development',exact=True).click()
    assert all(label=='Development' for label in tab.locator('.activity-date span').all_text_contents())
    tab.locator('#updates-project').select_option('Heretic2Remastered')
    assert all(label=='Heretic II Remastered' for label in tab.locator('.activity-project').all_text_contents())
    tab.goto(BASE+'/aitdremaster/',wait_until='networkidle')
    assert tab.locator('.gallery img[src*="/official/aitd-"]').count()==19
    # All real navigation destinations must render full pages on mobile, without an archive handoff.
    tab.set_viewport_size({'width':390,'height':844})
    originals=json.loads(Path('public/extra-pages.json').read_text(encoding='utf-8'))
    projects=json.loads(Path('public/github.json').read_text(encoding='utf-8'))['projects']
    paths=set(item['path'] for item in originals+projects)|{'/updates/','/title/jetpackgeorge/'}
    for path in sorted(paths):
        tab.goto(BASE+path,wait_until='domcontentloaded')
        tab.wait_for_selector('#app h1')
        assert tab.locator('#app h1').count()==1,path
        assert tab.evaluate('document.documentElement.scrollWidth <= innerWidth'),path
        assert tab.locator('a[href*="web.archive.org"]').count()==0,path
    assert not errors,errors
    context.close()
    offline=browser.new_context()
    tab=offline.new_page()
    tab.route('https://api.github.com/**',lambda route:route.abort())
    tab.goto(BASE+'/updates/',wait_until='networkidle')
    tab.get_by_text('live refresh temporarily unavailable',exact=False).wait_for()
    assert tab.locator('.activity-item').count()>0
    offline.close()
    browser.close()
    print(f'PASS: 23 project pages, project filters/search, 19 local screenshots, GitHub releases and commit filters, live refresh, offline fallback, and {len(paths)} mobile routes without archive links.')
