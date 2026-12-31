from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=str(Path.home()/'AppData/Local/ms-playwright/chromium-1260/chrome-win64/chrome.exe'),headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://localhost:5173',wait_until='networkidle')
    assert page.locator('.game-card').count()==6
    for y in range(0,5000,600):
        page.evaluate('(y)=>window.scrollTo({top:y,behavior:"instant"})',y)
        page.wait_for_timeout(150)
    page.wait_for_timeout(800)
    page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
    page.wait_for_timeout(100)
    page.screenshot(path='desktop.png',full_page=True)
    page.goto('http://localhost:5173/games-landing/',wait_until='networkidle')
    assert page.locator('.game-card').count()==21
    page.get_by_role('button',name='Horror',exact=True).click()
    assert page.locator('.game-card').count()==3
    page.get_by_role('button',name='All games',exact=True).click()
    page.get_by_role('searchbox').fill('Bunnimon')
    assert page.locator('.game-card').count()==1
    page.get_by_role('searchbox').fill('no such game')
    assert page.locator('.empty').count()==1
    page.goto('http://localhost:5173/parallax-home-2/',wait_until='networkidle')
    assert page.locator('h1').text_content()=='Georgie-Yolkie Enhanced'
    page.locator('[data-lightbox]').first.click()
    assert page.locator('dialog').is_visible()
    page.keyboard.press('Escape')
    page.locator('dialog').wait_for(state='detached')
    page.goto('http://localhost:5173/faq-page/',wait_until='networkidle')
    page.locator('summary').first.click()
    assert page.locator('details[open]').count()==1
    page.set_viewport_size({'width':390,'height':844})
    page.goto('http://localhost:5173',wait_until='networkidle')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.get_by_role('button',name='Open navigation').click()
    assert page.locator('nav').is_visible()
    page.locator('nav').get_by_role('link',name='Our games').click()
    assert '/games-landing/' in page.url
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    for image in page.locator('.game-cover img').all():
        image.scroll_into_view_if_needed()
    page.wait_for_timeout(800)
    broken=page.locator('img').evaluate_all('(imgs)=>imgs.filter(i=>i.complete && !i.naturalWidth).map(i=>i.src)')
    assert not broken,broken
    page.goto('http://localhost:5173',wait_until='networkidle')
    page.screenshot(path='mobile.png',full_page=False)
    assert not errors,errors
    print('PASS: desktop/mobile layouts, navigation, 21-game library, filters, search, gallery, FAQs, image loading, and no JavaScript errors.')
    browser.close()

