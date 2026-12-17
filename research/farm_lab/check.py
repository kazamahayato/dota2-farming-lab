"""Regression checks for cached partitions, accounting, forecast warmup and the local viewer."""
from lane import *
def test():
 manifest=pd.read_csv(HERE/'manifest.csv')
 assert len(manifest)==45 and manifest.groupby('player_cluster').fold.nunique().max()==1
 assert set(pd.read_csv(HERE/'audit.csv').lane_gap)=={0}
 b=pd.read_csv(HERE/'gold_batches.csv')
 assert (b[b.source=='lane']['diff']==0).all()
 assert b['diff'].sum()==pd.read_csv(HERE/'neutral_extra.csv').gap.sum()
 assert len(pd.read_csv(HERE/'screened.csv'))==206
 for offset in ('','_offset10'):
  v=pd.read_csv(HERE/f'lane_test{offset}.csv')
  assert len(v)==2700 and not v.duplicated(['match','lane','q']).any()
  assert not (v.error_t.notna()^(v.real.notna()&v.pred.notna())).any()
 for m in manifest.match:
  z=np.load(CACHE/str(m)/'lanes.npz')
  v=z['units'];assert (v[:,5]>0).all() and set(v[:,1])=={0,1,2}
  assert (v[:,8]<=np.repeat(np.arange(len(z['edges'])+1),np.diff(np.r_[0,z['edges'],len(v)]))).all()
 m=9143741984
 f=frames(m);q=610;past=actual(f[:q+1],0)[q-31:]
 assert 2477 not in f[q][:,0]%16384
 tw=towers(m,game(m))
 z,n=start(f[q],0,tw,q);old=z.copy()
 p,sim,hits=forecast(z,n,0,past)
 a,arm,log=forecast(z,n,0,past,7,0,(78.,150.),2.8)
 p2,sim2,_=forecast(z,n,0,past)
 assert np.array_equal(sim,sim2) and p==p2 and np.array_equal(z,old)
 assert np.array_equal(arm[0],sim[0]) and len(log)>0 and len(hits)==0 and a!=p
 assert len(pd.read_csv(HERE/'branches.csv'))==39
 print('45 partitions, 5400 lane windows, branch isolation and deterministic repeat passed')
def browser():
 from playwright.sync_api import sync_playwright
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='msedge',headless=True)
  page=browser.new_page(viewport={'width':1260,'height':870})
  errors=[]
  page.on('pageerror',lambda err:errors.append(str(err)))
  page.goto((HERE/'上路交汇实验.html').as_uri())
  assert page.locator('#scenario option').count()==6
  for j in range(6):
   page.select_option('#scenario',index=j)
   for i in range(page.locator('#mode option').count()):
    page.select_option('#mode',index=i)
    page.locator('#sec').evaluate('(x)=>{x.value=30;x.dispatchEvent(new Event("input"))}')
    assert '+30 s' in page.locator('#time').inner_text()
  page.select_option('#scenario',index=0);page.select_option('#mode',index=8)
  page.click('#play');page.wait_for_function('document.querySelector("#sec").value>0');page.click('#play')
  page.locator('#sec').evaluate('(x)=>{x.value=18;x.dispatchEvent(new Event("input"))}')
  page.screenshot(path=str(CACHE/'viewer.png'),full_page=True)
  page.set_viewport_size({'width':390,'height':844})
  print('mobile width',page.evaluate('document.documentElement.scrollWidth'))
  print('browser errors',errors);assert not errors
  browser.close()
if __name__=='__main__':
 test()
 if '--browser' in sys.argv:browser()
