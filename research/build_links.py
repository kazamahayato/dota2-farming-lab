from pathlib import Path
o=Path('pilot/links')
(o/'compare.html').write_text(Path('links.template.html').read_text(encoding='utf8').replace('__DATA__',(o/'data.json').read_text(encoding='utf8')),encoding='utf8')
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True)
 p=b.new_page();err=[];p.on('pageerror',lambda e:err.append(e))
 p.goto((o/'compare.html').resolve().as_uri())
 for i in range(3):
  p.select_option('#hero',index=i)
  for j in range(2):
   p.select_option('#view',index=j)
   for btn in p.locator('button').all():btn.click();assert p.locator('canvas').count()==15
 assert not err,err
 print('ok');b.close()
