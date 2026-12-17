from laststep import *
V=Path('pilot/return_lane');V.mkdir(exist_ok=True)
def savev(z,k):z.to_csv(V/(k+'.csv'),encoding='utf-8-sig',index=False,float_format='%.5f')
f=pd.read_csv(D/'departure.csv').merge(pd.read_csv(D/'detail.csv')[['match','t','b','lane','x','y','cx','cy','target']],validate='one_to_one')
a0=pd.read_csv(H/'attacks.csv').query('own==1 and direct==1').sort_values('t')
evt=pd.read_csv('pilot/cycles/events.csv').query("kind=='J'")
def trace(r,expanded=False):
 k=int(r['match']);s=int(r['slot']);side=s//5
 log=a0[a0.match==k];p=herotrack(k);fr=frames(k)
 game=json.load(open(f'local/games/{k}.json','rb'))
 combat=np.array([x['t'] for x in pvp(game) if s in (x['a'],x['v'])])
 g=pd.read_csv(f'local/games/{k}.csv');g=g[(g.slot==s)&(g.gold>0)&(g.reason.isin([13,14]))].sort_values('t')
 j=evt[evt.match==k];tm=g.t.to_numpy();money=np.cumsum(np.vstack([np.zeros(2),g.gold.to_numpy()[:,None]*(g.reason.to_numpy()[:,None]==np.array([13,14]))]),axis=0)
 def income(t,b):
  return money[np.searchsorted(tm,b-.0015)]-money[np.searchsorted(tm,t+.0015)]
 strikes=[]
 for z in log[log.friend==0].itertuples():
  if z.t<600:continue
  loc=p(z.t)[s]
  if loc[0]<0:continue
  if np.isfinite(z.distance):
   if z.distance>10:continue
   l=int(z.lane);pt=[z.x,z.y];method='unit'
  else:
   units=fr[int(z.t)]
   units=units[units[:,2]!=side]
   if len(units)==0:continue
   ds=norm(units[:,3:5]-loc);u=units[ds.argmin()]
   if ds.min()>6:continue
   l=int(u[1]);pt=u[3:5];method='near'
  strikes.append((z.t,lanes[l],pt[0],pt[1],z.left==0,method))
 hits=pd.DataFrame(strikes,columns='t lane x y kill method'.split())
 data=[]
 if expanded:
  import gzip
  lines=gzip.open(f'local/micro/{k}.gz','rb').read().splitlines()
  ts=[float(l.split(b' ',1)[0]) for l in lines]
  def units(t,m,team):
   u=np.fromstring(lines[bisect_right(ts,t)-1],sep=' ')[21:].reshape(-1,6)
   return u[(u[:,1]==team)&(norm(u[:,2:4]-m)<=9)]
  stamps=set()
  for line in Path(f'local/transition/{k}.txt').read_text().splitlines():
   u=line.split()
   if u[0]=='A' and int(u[2])==s and u[3:5]==['true','false'] and 'neutral_' not in u[5] and ('goodguys' in u[5])==(s>=5) and u[6].startswith('npc_dota_hero_') and 600<=float(u[1])<1200:stamps.add(float(u[1]))
  den=log[(log.friend==1)&(log.left==0)]
  loc=K[(K.match==k)&(K.t.isin(stamps))].groupby('t')
  keep=[]
  for t,h in loc:
   m=h[['x','y']].mean().to_numpy()
   if norm(p(t)[s]-m)>10 or len(units(t+.45,m,1-side)) or any(t<u<=t+.45 for u in stamps):continue
   ally=units(t-.12,m,side)
   if not (ally[:,4]<=ally[:,5]*.5).any():continue
   d1=any(norm(p(dt)[s]-m)<=9 for dt in den.t if t+.1<dt<=t+2)
   keep.append(dict(match=k,hero=r['hero'],group=r['group'],t=t,b=t+.45,den2=int(d1),lane=h.lane.iloc[0],x=m[0],y=m[1]))
  cases=pd.DataFrame(keep)
 else:cases=f[f.match==k]
 for v in cases.itertuples(index=False):
  row=v._asdict();t=v.t
  more=hits[hits.t>v.b+.001]
  for key,b in [('next',more),('lh',more[more.kill]),('same',more[more.lane==v.lane]),('unit',more[more.method=='unit'])]:
   if not len(b):continue
   e=b.iloc[0];u=e.t
   gl,gj=income(t,u)
   w=j[(j.t>t+.0015)&(j.t<u-.0015)]
   row.update({key+'_t':u,key+'_s':u-t,key+'_lane':e.lane,key+'_gold':gj,key+'_creeps':len(w),key+'_camps':w.camp.nunique(),key+'_waves':len(w.dropna(subset=['spawn','camp']).drop_duplicates(['camp','spawn']))})
   if key=='next':
    row.update(x1=e.x,y1=e.y,method=e.method,return_same=int(e.lane==v.lane),contact=int(any((combat>=int(t))&(combat<=int(u)))),died=int(any(p(q)[s,0]<0 for q in range(int(t)+1,int(u)+1))),gold_per_min=gj*60/(u-t),lane_before=gl,unknown=w.spawn.isna().sum(),last_wild_s=w.t.max()-t,after_wild=u-w.t.max(),neutral_detail=' | '.join(f'{a.t:.3f} {a.camp} {a.unit}' for a in w.itertuples()))
  for seconds in [30,45,60,90]:
   gl,gj=income(t,t+seconds)
   row[f'l{seconds}']=gl;row[f'j{seconds}']=gj;row[f'both{seconds}']=gl+gj
  data.append(row)
 return data
if __name__=='__main__':
 z=pd.DataFrame([w for r in games for w in trace(r)]);savev(z,'outcomes')
 v=z[z.clear_low==1];savev(v,'opportunity')
 print(z.groupby('group').agg(n=('t','size'),valid=('next_s','count'),lh=('lh_s','count'),un=('unknown','sum'),proxy=('lane_before',lambda x:(x>0).sum())))
 print(v.groupby('group').agg(n=('t','size'),valid=('next_s','count'),games=('match','nunique'),lh=('lh_s','count'),same=('return_same','sum'),pvp=('contact','sum'),death=('died','sum'),s=('next_s','median'),gold=('next_gold','median'),un=('unknown','sum'),proxy=('lane_before',lambda x:(x>0).sum())))
 print(v[v.group=='传奇'][['match','hero','t','den2','denied','next_s','next_gold','next_camps','lh_s','return_same','contact','died','j60','l60','method']].sort_values(['den2','t']).round(2).to_string(index=False))
