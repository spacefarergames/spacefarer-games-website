from pathlib import Path
import json
from playwright.sync_api import sync_playwright

CHROME=Path.home()/'AppData/Local/ms-playwright/chromium-1260/chrome-win64/chrome.exe'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=str(CHROME),headless=True)
    tab=browser.new_page(viewport={'width':1440,'height':1000})
    errors=[]
    tab.on('pageerror',lambda error:errors.append(str(error)))
    tab.goto('http://localhost:5173/parallax-home-2/',wait_until='networkidle')
    assert tab.locator('.product-actions .purchase-primary').get_attribute('href')=='https://store.steampowered.com/app/3241020/'
    assert '8 GB RAM' in tab.locator('#requirements').inner_text()
    assert '16 GB RAM' in tab.locator('#requirements').inner_text()
    before=tab.locator('.showcase-stage img').get_attribute('src')
    tab.locator('[data-screen="1"]').click()
    assert tab.locator('.showcase-stage img').get_attribute('src')!=before
    assert tab.locator('[data-screen="1"]').get_attribute('aria-pressed')=='true'
    tab.locator('[data-screen-step="1"]').click()
    assert tab.locator('[data-screen="2"]').get_attribute('aria-pressed')=='true'
    tab.locator('.showcase-stage').click()
    assert tab.locator('dialog').is_visible()
    tab.keyboard.press('Escape')
    tab.locator('dialog').wait_for(state='detached')
    tab.goto('http://localhost:5173/castlevania-64-recomp-remaster/',wait_until='networkidle')
    download=tab.locator('.product-actions .purchase-primary').get_attribute('href')
    assert 'v2.0.4/Castlevania64-HD-Recomp-2.0.4-Windows-x64.zip' in download
    assert tab.locator('#requirements').count()==1
    tab.goto('http://localhost:5173/aitdremaster/',wait_until='networkidle')
    assert tab.locator('.multipart-note').count()==1
    assert 'AITD_REHAUNTED_2.5.0.01010_Win64.zip' in tab.locator('.product-actions .purchase-primary').get_attribute('href')
    assert tab.locator('.preview-download').get_attribute('href').endswith('/3.0.0_Unity')
    tab.goto('http://localhost:5173/vcard/',wait_until='networkidle')
    assert tab.locator('.family-card').count()==3
    assert tab.locator('img[src*="brand-sheet"]').count()==0
    assert tab.locator('.founder-portrait img').get_attribute('src').endswith('/jake-spacefarer.png')
    assert tab.locator('.studio-original-graphics img').count()>=8
    assert float(tab.locator('body').evaluate('(e)=>getComputedStyle(e).fontSize.replace("px","")'))>=17
    tab.set_viewport_size({'width':390,'height':844})
    for path in ['/','/vcard/','/parallax-home-2/','/lotzo/','/castlevania-64-recomp-remaster/','/aitdremaster/']:
        tab.goto('http://localhost:5173'+path,wait_until='networkidle')
        assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth'),path
        assert tab.locator('#app h1').count()==1
    assert not errors,errors
    browser.close()
    print('PASS: full artwork, screenshot navigation/lightbox, sourced game specs, latest player download, multipart release handling, character family, branded portrait, studio graphics and readable mobile layouts.')
