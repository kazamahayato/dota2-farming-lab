from spread import *
from collections import Counter,defaultdict
import math,bisect
folder=Path('pilot/towers');folder.mkdir(exist_ok=True)
states=np.load(out/'seconds.npy')
def extract_kills(j,r):
 k=r['match'];slot=int(r['slot']);dire=slot>=5
 text=Path('local/deaths',k+'.txt')
 if not text.exists():return [],0
 m=json.loads(Path('local/games',k+'.json').read_bytes())
 st=states[states[:,0]==j];assert len(st)==m['durationSeconds']
 towers={};deaths=defaultdict(list);kills=[]
 for line in text.read_text().splitlines():
  v=line.split()
  if v[0]=='T':towers[tuple(map(int,v[1:3]))]=np.array(v[3:],float)
  if v[0]=='D' and (v[3]=='true')==dire and min(map(float,v[4:6]))>0:
   deaths[v[7]=='true'].append((float(v[1]),int(v[2]),float(v[4]),float(v[5]),int(v[6])))
  if v[0]=='K' and int(v[2])==slot and ('goodguys' in v[3])==dire and 0<=float(v[1])<len(st):
   kills.append((float(v[1]),'siege' in v[3]))
 coords={b['name']:towers[b['x'],b['y']] for b in m['buildings'] if 'tower1_' in b['name']}
 lost={e['building'].removeprefix('npc_dota_'):e['time'] for e in m.get('buildingKills') or []}
 used=set();data=[]
 for t,siege in sorted(kills):
  d=deaths[siege];i=bisect.bisect_left(d,(t-.002,))
  candidates=[]
  for z in range(i,len(d)):
   if d[z][0]>t+.135:break
   if (siege,z) not in used:candidates.append(z)
  if not candidates:continue
  z=min(candidates,key=lambda x:abs(d[x][0]-t-.067))
  dt,l,x,y,idx=d[z];used.add((siege,z))
  if any(d[u][1]!=l or math.dist(d[u][2:4],(x,y))>6 for u in candidates):continue
  lane=['top','mid','bot'][l]
  own,opp=[side+'_tower1_'+lane for side in (['badguys','goodguys'] if dire else ['goodguys','badguys'])]
  a,b=coords[own],coords[opp];p=np.array([x,y])
  frac=np.dot(p-a,b-a)/np.dot(b-a,b-a)
  da,db=math.dist(p,a),math.dist(p,b)
  _,_,ok,gap,hx,hy,_,_=st[int(t)]
  spread=int(ok and gap>=16)
  data.append(dict(group=r['group'],hero=r['hero'],match=k,t=t,lane=lane,role_lane='mid' if l==1 else ('safe' if (l==0)==dire else 'off'),x=x,y=y,own_x=a[0],own_y=a[1],opp_x=b[0],opp_y=b[1],own_dist=round(da,3),opp_dist=round(db,3),progress=round(frac,5),zone=int(np.searchsorted([0,1/3,2/3,1],frac)),own_live=int(t<lost.get(own,1e9)),opp_live=int(t<lost.get(opp,1e9)),spread=spread,lag=round(dt-t,4),candidates=len(candidates)))
 return data,len(kills)
if __name__=='__main__':
 allrows=[];n=0
 for j,r in enumerate(games):
  a,count=extract_kills(j,r);allrows+=a;n+=count
 print(len(set(v['match'] for v in allrows)),len(allrows),n,Counter(round(v['lag'],2) for v in allrows).most_common(6))
 with (folder/'kills.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
 for g in groups:
  a=[v for v in allrows if v['group']==g and v['spread']]
  print(g,len(a),sum(v['own_live']*v['opp_live'] for v in a),Counter(v['zone'] for v in a))
