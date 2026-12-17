from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as w:
 b=w.chromium.launch(channel='msedge',headless=True);p=b.new_page(viewport={'width':1080,'height':940})
 p.on('pageerror',lambda e:print(e));p.goto((Path('pilot/entry/地图.html')).resolve().as_uri())
 print(p.locator('article').all_inner_texts()[0][-150:])
 assert p.locator('option').count()==319
 p.locator('#forward').click();assert '1 /' in p.locator('#tm').inner_text()
 p.locator('select').first.select_option(index=2)
 p.locator('#all').check();p.locator('#reset').click()
 p.locator('#am').click();p.locator('#tick').press('End')
 p.screenshot(path='pilot/entry/地图预览.png',full_page=True)
 print(p.locator('aside').all_inner_texts())
 assert '14.0' in p.locator('aside').first.inner_text()
 p.locator('#play').click();p.wait_for_timeout(650);p.locator('#play').click()
 assert int(p.locator('#tick').input_value())>0
 b.close()
