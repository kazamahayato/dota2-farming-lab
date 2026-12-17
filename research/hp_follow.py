from hp_waves import *
v=pd.read_csv(H/'waves.csv');v=v[(v['mode']=='attack')&(v.a0>0)].copy()
def ids(x):return set(map(lambda a:int(float(a)),str(x).split()))
def verify(k,b):
 frames0=frames(k)
 @lru_cache(None)
 def cells(q):return {int(a[0]):a for a in frames0[q]}
 cross=defaultdict(list)
 for w in rows(f'pilot/resources/{k}_lane.csv'):
  if int(w['enemy'])>=2 and int(w['ally'])>=2:
   cross[int(w['second']),w['lane']].append(np.array([float(w['x'])+.5,float(w['y'])+.5]))
 changes=defaultdict(list)
 for row in hpfile(k):
  if row.startswith('U '):
   _,t,i,bef,aft,_,x,y=row.split()
   changes[int(float(t))].append((float(t),int(i),int(aft)))
 for row in Path(f'local/deaths/{k}.txt').read_text().splitlines():
  if row[0]=='D':
   z=row.split();changes[int(float(z[1]))].append((float(z[1]),int(z[6]),0))
 for r in b.itertuples():
  q=r.sec;l=lanes.index(r.lane);ally=ids(r.aids);enemy=ids(r.eids)
  init=cells(q)
  a=np.array([init[i][3:5] for i in sorted(ally)])
  e=np.array([init[i][3:5] for i in sorted(enemy)])
  d=norm(a[:,None]-e[None,:]);i,j=np.unravel_index(d.argmin(),d.shape)
  p=(a[i]+e[j])/2
  tr,arc=roads[l];start=arc[tr.query(p)[1]];sign=1-2*r.side
  row=dict(index=r.Index,separation=d.min(),pair_x=p[0],pair_y=p[1],prev_arc=start)
  for name,pack in [('a',ally),('e',enemy)]:
   hp={i:init[i][5] for i in pack}
   for at,i,after in sorted(changes[q]):
    if at<r.hit_t-.002 and i in hp:hp[i]=after
   row[name+'hp_pre']=sum(hp.values())
   row[name+'n_pre']=sum(h>0 for h in hp.values())
   row[name+'low_pre']=sum(0<h<=init[i][6]/2 for i,h in hp.items())
  row['net_pre']=row['ahp_pre']-row['ehp_pre']
  for dt in (5,10,15,20):
   hp=cells(q+dt)
   row['az'+str(dt)]=sum(u[5] for u in hp.values() if u[1]==l and u[2]==r.side and math.dist(u[3:5],p)<=12)
   row['ez'+str(dt)]=sum(u[5] for u in hp.values() if u[1]==l and u[2]!=r.side and math.dist(u[3:5],p)<=12)
  row['both_dead']=int(r.a10==0 and r.e10==0)
  for t in range(q+12,min(q+46,len(frames0))):
   options=[]
   for w in cross[t,r.lane]:
    delta=sign*(arc[tr.query(w)[1]]-start)
    if abs(delta)>65:continue
    fresh=[u for idx,u in cells(t).items() if u[1]==l and idx not in ally|enemy and math.dist(u[3:5],w)<=9]
    if sum(a[2]==r.side for a in fresh)<2 or sum(a[2]!=r.side for a in fresh)<2:continue
    options.append((abs(delta),delta,w))
   if options:
    ab,delta,xy=min(options,key=lambda a:a[0])
    row.update(next_sec=t,wait=t-q,next_x=xy[0],next_y=xy[1],move=delta,abs_move=ab,stay=int(ab<=10),forward=int(delta>10),back=int(delta< -10))
    break
  yield row
q=pd.DataFrame([x for k,b in v.groupby('match') for x in verify(k,b)]).set_index('index')
b=v.join(q)
b['stage']=np.select([b.minute<10,b.minute<20],['early','middle'],default='late')
b['part']=np.select([b.net0<-200,b.net0>200],['behind','ahead'],default='balanced')
b['bracket']=np.select([b.net_pre<-200,b.net_pre>200],['behind','ahead'],default='balanced')
b['deny_any']=(b.deny_lh>0).astype(int);b['nonkill_ally']=(b.deny_nonkill>0).astype(int)
b['frac']=b.attack_lh/b.e0;b['hit_fraction']=b.attack_dmg/b.ehp0
b['zone_delta']=b.az10-b.ez10
b['abs10']=b.net10.abs();b['abs5']=b.net5.abs();b['first_ally']=b.initial_friendly
b['count_equal']=b.a0==b.e0
savehp(b,'before_after')
for y in [b[(b.stage=='early')&(b.part=='balanced')],b[(b.stage=='early')&(b.bracket=='balanced')&(b.an_pre>0)&(b.en_pre>0)]]:
 print(y.groupby('group').agg(n=('sec','size'),pre=('net_pre','mean'),hp10=('net10','mean'),both_dead=('both_dead','mean'),low=('alow_pre','mean'),dn=('deny_any','mean'),lh=('attack_lh','mean'),dmg=('attack_dmg','mean'),new=('move','count'),wait=('wait','mean'),move=('move','mean'),ab=('abs_move','median'),same=('stay','mean'),forward=('forward','mean')).round(2).to_string())
print('equal early')
print(b[(b.minute<10)&b.count_equal].groupby('part')[['net0','net10','move','abs_move','forward','push','stay','wait']].mean().round(2))
