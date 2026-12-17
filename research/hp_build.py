from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path('pilot/health')
target=p/'兵线观察.html'
target.write_text(Path('hp_view.html').read_text(encoding='utf-8-sig').replace('__DATA__',(p/'samples.json').read_text(encoding='utf8')),encoding='utf8')
with sync_playwright() as w:
 b=w.chromium.launch(channel='msedge',headless=True)
 t=b.new_page(viewport={'width':1180,'height':850})
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.goto(target.resolve().as_uri())
 assert t.locator('#diff').inner_text()=='-46'
 assert '反补' in t.locator('#list button').nth(2).inner_text()
 assert '正补' in t.locator('#list button').nth(3).inner_text()
 t.locator('#list button').nth(2).click()
 t.screenshot(path=str(p/'预览.png'),full_page=True)
 t.locator('#tick').press('End')
 assert t.locator('#diff').inner_text()=='-97'
 t.locator('#late').click()
 print(t.locator('#result').inner_text())
 t.locator('#rank').select_option(index=0);t.locator('#hero').select_option(index=0)
 t.locator('#phase').select_option(index=0);t.locator('#balance').select_option(index=0)
 print(t.locator('#n').inner_text())
 assert t.locator('#sample option').count()==1459
 t.locator('#early').click();t.locator('#play').click();t.wait_for_timeout(1000);t.locator('#play').click()
 assert t.locator('#tick').input_value()=='1'
 print(errors);assert not errors
 b.close()
