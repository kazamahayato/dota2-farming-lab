from fetch import *
from collections import defaultdict
import functools
@functools.lru_cache(None)
def meta(k):
 d=get(k,'')
 return d['duration'],d.get('replay_url'),[(p['hero_id'],(p.get('rank_tier') or 0)//10,p['last_hits'],p.get('leaver_status')) for p in d['players']]
@functools.lru_cache(None)
def role(k,h):
 p=next(x for x in json.loads(file(k,'json').read_bytes())['players'] if x['heroId']==h)
 return p['position']
def options():
 a=defaultdict(list)
 for k in dict.fromkeys(k for i,h,k in lineup()):
  if not (L/f'{k}.json').exists():continue
  t,url,ps=meta(k)
  if not url or any(p[-1] for p in ps):continue
  for h,i,lh,l in ps:
   if h in H and i in range(5,9) and lh*60/t>=4.5:a[i,h].append(k)
 return a
def status():
 for pair,ids in sorted(options().items()):
  print(pair,len(ids),[role(k,pair[1]) for k in ids if file(k,'json').exists()])
if __name__=='__main__':
 seen=set()
 with cf.ThreadPoolExecutor(8) as ex:
  for _ in range(110):
   a=options();done=0
   for (i,h),ks in a.items():
    good=[k for k in ks if file(k,'json').exists() and role(k,h)==1]
    if len(good)>=3:done+=1;continue
    active=[k for k in ks if k in seen and not file(k,'json').exists() and not file(k,'fail').exists()]
    for k in ks:
     if len(good)+len(active)>=3:break
     if k in seen or file(k,'fail').exists() or file(k,'json').exists():continue
     seen.add(k);active.append(k);ex.submit(task,k)
   if done==12:break
   time.sleep(4)
