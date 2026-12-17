from collect import *
import random
def grab(q):
 try:return get(*q)
 except Exception as e:print(str(e)[:70])
def batch(items):
 with cf.ThreadPoolExecutor(4) as ex:
  for x in items:
   if not (L/(str(x[0])+'.json')).exists():ex.submit(grab,x);time.sleep(1.25)
if __name__=="__main__":
 batch([('heroes','heroes'),('stats','heroStats')]+[(f'pub{i}_{j}',f'publicMatches?min_rank={i*10}&max_rank={i*10+9}&less_than_match_id={9143800000-j*19000}') for j in range(1,11) for i in range(5,9)]+[(x['match_id'],'matches/'+str(x['match_id'])) for x in get('list0','') if x['duration']>=1500 and x.get('version')])
