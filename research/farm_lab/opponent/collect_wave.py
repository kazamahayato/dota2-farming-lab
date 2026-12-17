"""Use public match pages, then public replay links. Cache only under local/."""
import time, requests, json, concurrent.futures as cf, re, shutil, sys
from pathlib import Path
base=Path(__file__).resolve().parents[2]/'local'
pool=base/'opp';pool.mkdir(exist_ok=True)
def log(*args): print(*args,flush=True)
last=0
def od(name,route):
 global last
 p=pool/(str(name)+'.json')
 if p.exists(): return json.loads(p.read_bytes())
 for attempt in range(3):
  time.sleep(max(0,last+1.12-time.monotonic()))
  last=time.monotonic()
  try:
   r=requests.get('https://api.opendota.com/api/'+route,timeout=13)
   if r.status_code==429:
    time.sleep(max(15,int(r.headers.get('retry-after',30))))
    continue
   r.raise_for_status();v=r.json()
   if not v:continue
   p.write_bytes(r.content)
   return v
  except Exception as e:log('metadata',name,str(e)[:80]);time.sleep(3)
 return None
def down(k,url):
 out=pool/f'{k}.raw'
 if out.exists():return True
 if not re.match(r'^https?://replay[\w.-]*\.(valve\.net|dota2\.com\.cn)/570/\d+_\d+\.dem\.(bz2|zst)$',url):
  log('skip url',k,url[:70]);return False
 for i in range(2):
  try:
   if shutil.disk_usage(pool).free < 12*1024**3: return False
   with requests.get(url,timeout=(9,40),stream=True) as r:
    r.raise_for_status()
    tmp=out.with_suffix('.part')
    with tmp.open('wb') as f:
     for block in r.iter_content(262144): f.write(block)
   with tmp.open('rb') as f: assert f.read(3) in (b'BZh',bytes.fromhex('28b52f'))
   assert tmp.stat().st_size>1000000
   tmp.replace(out);log('saved',k,out.stat().st_size);return True
  except Exception as e:
   if i: log('download',k,str(e)[:85])
   time.sleep(2)
 return False
def collect(goal):
 futures={}
 with cf.ThreadPoolExecutor(5) as ex:
  for j in range(130):
   i=[8,7,8,6,5][j%5]
   key=9147430000-j*17320
   page=od('pub'+str(j),f'publicMatches?min_rank={i*10}&max_rank={i*10+9}&less_than_match_id={key}')
   if not page:continue
   a=[x for x in page if x['lobby_type']==7 and x['game_mode']==22 and x['duration']>=1050 and 1 in x['radiant_team']+x['dire_team']]
   log('page',j,len(a))
   for x in a:
    k=x['match_id']
    if k in futures or (base/f'games/{k}.raw').exists():continue
    d=od(k,f'matches/{k}')
    if not d or not d.get('replay_url') or len(d['players'])!=10 or any(p.get('leaver_status') for p in d['players']) or d['start_time']<1795507200:continue
    p=next(p for p in d['players'] if p['hero_id']==1)
    log('candidate',k,p.get('rank_tier'),d['duration'])
    futures[k]=ex.submit(down,k,d['replay_url'])
    if sum(not f.done() or f.result() for f in futures.values())>=goal:return
if __name__=='__main__':collect(int(sys.argv[1]))

