from meeting import *
from playwright.sync_api import sync_playwright
b=pd.read_csv(B/'mapdata.csv')
cols='match group hero side lane sec time next_sec next_time elapsed x y nx ny length shift interfere rn rhp dn dhp pre_hp bx by ctrl diff_shift stage nearest live hid'.split()
view=dict(rows=json.loads(b[cols].to_json(orient='records')),camps=camps.tolist(),lines=[r[['x','y']].values.round(2).tolist() for k,r in pd.read_csv(F/'roads.csv').groupby('lane')])
target=B/'交汇点地图.html'
target.write_text(Path('meeting_view.html').read_text(encoding='utf-8-sig').replace('__DATA__',json.dumps(view,ensure_ascii=False,allow_nan=False,separators=(',',':'))),encoding='utf8')
with sync_playwright() as w:
 browser=w.chromium.launch(channel='msedge',headless=True)
 t=browser.new_page(viewport={'width':1220,'height':900})
 errors=[];t.on('pageerror',lambda e:errors.append(str(e)))
 t.goto(target.resolve().as_uri());print(t.locator('#title').inner_text(),t.locator('#pos').inner_text())
 assert t.locator('#sample option').count()==len(b)
 assert t.locator('tbody tr').count()==28
 assert '79.46' in t.locator('#pos').inner_text()
 t.screenshot(path=str(B/'预览.png'),full_page=True)
 t.locator('tbody tr').nth(2).click();print(t.locator('#pick').inner_text())
 t.locator('#example').click();assert '147.13' in t.locator('#pos').inner_text();t.locator('#top').click();assert '79.46' in t.locator('#pos').inner_text();t.locator('#clean').check();t.locator('#live').check()
 t.locator('#reset').click();t.locator('#sample').select_option(index=int(np.where(b.bx.isna())[0][0]))
 assert '不足' in t.locator('#base').inner_text()
 assert not errors,errors
 browser.close()
