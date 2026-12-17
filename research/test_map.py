from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="msedge",headless=True)
 page=b.new_page(viewport={'width':1160,'height':950})
 page.on("pageerror",lambda e: print(e))
 page.goto(Path('pilot/resources/map.html').resolve().as_uri())
 page.wait_for_function("document.querySelector('#clock').textContent==='10:00'",timeout=5000)
 print(page.locator('aside').inner_text()[:150])
 page.locator('#pick').select_option(index=44)
 page.wait_for_function("document.querySelector('#who').textContent.includes('Monkey')",timeout=5000)
 page.locator('#play').click()
 page.wait_for_function("document.querySelector('#clock').textContent!=='10:00'",timeout=3000)
 print(page.locator('#clock').inner_text(),page.locator('#pick option').count())
 b.close()
