from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path('pilot/route33')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 tab=b.new_page(viewport={'width':1200,'height':970});err=[]
 tab.on('pageerror',lambda e:err.append(str(e)))
 tab.goto((p/'兵野路线.html').resolve().as_uri())
 print(err,tab.locator('#title').inner_text())
 tab.screenshot(path=str(p/'预览.png'),full_page=True)
 for opt,n in [('all',71),('op',27),('band',22)]:
  tab.select_option('#filter',opt)
  assert tab.locator('#case option').count()==n
  tab.evaluate('()=>{for (let x of data.cases) {select(x.rid);jump(0); jump(x.duration);if (document.querySelector("#map").innerHTML.includes("NaN"))throw Error(x.rid)}}') if opt=='all' else None
 tab.click('[data-i="140"]');tab.click('#clash');print(tab.inner_text('#position'),tab.inner_text('#moment'));tab.click('#last');print(tab.inner_text('#moment'))
 print(err)
 b.close()
