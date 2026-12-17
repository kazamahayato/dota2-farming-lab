from pool import *
from collections import Counter
def pubs(i):
 a=[get('old'+str(i),'')]+[json.loads(f.read_bytes()) for f in L.glob(f'pub{i}_*.json')]
 return {x['match_id']:x for m in a for x in m if x['lobby_type']==7 and x['duration']>=1300 and x['game_mode']==22}
def pros():
 for x in get('list0',''):
  k=x['match_id']
  if (L/f'{k}.json').exists():
   for p in get(k,'')['players']:
    if p.get('lane_role')==1 and p['last_hits']>x['duration']/16:yield p['hero_id'],k
if __name__=='__main__':
 print(Counter(h for h,k in pros()))
 for i in range(5,9):
  m=pubs(i);c=Counter(h for x in m.values() for h in x['radiant_team']+x['dire_team'])
  print(i,len(m),[(h,c[h]) for h in (49,145,48,114,1,44,93,54)])
