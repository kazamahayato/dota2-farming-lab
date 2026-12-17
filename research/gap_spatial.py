from gapcheck import *
def features(k,b):
 s=int(next(r['slot'] for r in games if int(r['match'])==k))
 frames=[]
 for line in Path(f'local/transition/{k}.txt').read_text().splitlines():
  if line.startswith('P '):frames.append(np.array(line.split()[1:],float))
 f=np.array(frames);ts=f[:,0];xy=f[:,1:].reshape(-1,10,2)
 def heroes(t):return xy[ts.searchsorted(t,side='right')-1]
 creeps=gzip.open(f'local/creeps/{k}.gz','rt').read().splitlines()
 def units(t):
  c=np.fromstring(creeps[int(t)],sep=' ')[1:].reshape(-1,5)
  c[:,3:]+=.5
  return c[c[:,2]!=s//5],c[c[:,2]==s//5]
 lane=K[K.match==k]
 for r in b.itertuples():
  t=r.t;players=heroes(t);p=players[s]
  enemy,own=units(t)
  if not len(enemy):continue
  d=norm(enemy[:,3:]-p);n=enemy[d.argmin()];q=n[3:]
  assert abs(d.min()-r.dist)<.001
  near=(norm(enemy[:,3:]-q)<=8)&(enemy[:,1]==n[1])
  ids=set(enemy[near,0]);old,_=units(t-3)
  before=old[old[:,0]==n[0]]
  close=norm(before[0,3:]-p)-r.dist if len(before) else np.nan
  mates=players[(np.arange(10)//5==s//5)&(np.arange(10)!=s)&(players[:,0]>0)]
  foes=players[(np.arange(10)//5!=s//5)&(players[:,0]>0)]
  rec=dict(cycle=r.cycle,mode=r.mode,lane=['top','mid','bot'][int(n[1])],side=s//5,approach=close,n_enemy=len(ids),n_own=sum(norm(own[:,3:]-q)<=8),ally=min(norm(mates-q),default=200),foe=min(norm(foes-q),default=200))
  rec['ally_closer']=int(rec['ally']<r.dist)
  rec['foe_closer']=int(rec['foe']<r.dist)
  rec['meet']=int(rec['n_own']>0)
  future=lane[(lane.t>t)&(lane.t<=t+15)].sort_values('t')
  rec['same15']=int(len(future)>0 and future.lane.iloc[0]==rec['lane'])
  for col in ['near15','track15','other15','present15','reach4','reach6','reach8']:rec[col]=0
  rec['min15']=200
  for j in range(1,16):
   h=heroes(t+j)[s];e,_=units(t+j)
   if h[0]<0 or not len(e):continue
   dist=norm(e[:,3:]-h);tracked=np.isin(e[:,0],list(ids))&(e[:,1]==n[1])
   if j==4:
    rec['min4']=dist.min()
    rec['hero4']=r.dist-min(norm(enemy[:,3:]-h))
    rec['wave4']=r.dist-min(norm(e[:,3:]-p))
    rec['joint4']=r.dist-dist.min()-rec['hero4']-rec['wave4']
    rec['hx4'],rec['hy4']=h
    rec['qx4'],rec['qy4']=e[dist.argmin(),3:]
    rec['same4']=int(tracked[dist.argmin()])
    rec['same_lane4']=int(e[dist.argmin(),1]==n[1])
    rec['ally_new']=min(norm(heroes(t+4)[(np.arange(10)//5==s//5)&(np.arange(10)!=s)]-e[dist.argmin(),3:]))
    rec['nodes4']=int(len(e))
    if len(before):
     pred=q+(q-before[0,3:])*4/3
     rec['proj4']=norm(pred-p)-norm(pred-h)
     rec['pred_dx'],rec['pred_dy']=pred-p
    if any(tracked):
     rec['fixed_pack4']=r.dist-min(dist[tracked])
    rec['gain_any4']=r.dist-dist.min()
   rec['min15']=min(rec['min15'],dist.min())
   for m in [4,6,8]:
    if dist.min()<=m:rec['reach'+str(m)]=1
   if dist.min()<=6:
    if not rec['near15']:
     rec['tnear']=j;rec['near15']=1
     rec['track15']=int(any(tracked&(dist<=6)))
     rec['other15']=int(not rec['track15'])
   if j==5:
    rec['present5']=int(any(tracked))
    if any(tracked):rec['toward5']=r.dist-min(norm(e[tracked,3:]-p))
   if min(norm(e[:,3:]-p))<=10:rec['present15']=1
  yield rec
if __name__=='__main__':
 a=pd.read_csv(R/'forward.csv')
 ft=pd.DataFrame([v for k,b in a.groupby('match') for v in features(k,b)])
 o=a.merge(ft,how='left',on=['cycle','mode'],validate='1:1')
 write(o,'spatial')
 y=o[(o['mode']=='exit')&o.group.isin(pair)]
 for u in (y,y[y.dist.between(15,25)]):
  print(u.groupby('group')[['approach','n_enemy','n_own','meet','ally_closer','foe_closer','present5','toward5','present15','gain_any4','near15','track15','other15','same15','local15']].mean().T.round(3))
  print(u.groupby(['group','near15']).local15.agg(['sum','size','mean']))
