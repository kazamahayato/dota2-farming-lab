"""As-of replay features. History ends at q. All supervised events are strictly later than q."""
from extract import OUT,ROOT,HERE,rows
import numpy as np,pandas as pd,hashlib,os,json
from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
HERE=HERE/'route_bc'
CAMPS=(pd.read_csv(ROOT/'camps.csv')[['x','y']].values+.5-128)*128
TOWERS=np.array([[(t['x']+.5-128)*128,(t['y']+.5-128)*128] for t in json.loads((ROOT/'local/opp/9143741984.state').read_bytes())['towers'] if 'tower1' in t['name']])
Q=np.arange(541,921); HZ=np.array([2,5,10,20])
def past(d,q):
 a=d.sort_values(['t','tick']);ix=a.t.to_numpy().searchsorted(q,side='right')-1
 assert ix.min()>=0
 out=a.iloc[ix].reset_index(drop=True)
 assert np.all(out.t<=q)
 return out
def entities(read):
 u=read('U').drop_duplicates('handle').set_index('handle')
 p=read('P').sort_values(['handle','tick'])
 p['q']=np.ceil(p.t).astype(int)
 p=p.drop_duplicates(['handle','q'],keep='last')
 end=read('D').groupby('handle').t.min().apply(np.ceil)
 to=np.minimum(p.groupby('handle').q.shift(-1).fillna(921).to_numpy(),p.handle.map(end).fillna(921).to_numpy())
 start=np.maximum(p.q,541).to_numpy()
 count=np.maximum(0,np.minimum(to,921)-start).astype(int)*(p.life.eq(0)&p.hp.gt(0)).to_numpy()
 ix=np.repeat(np.arange(len(p)),count)
 z=p.iloc[ix].copy()
 z['q']=start[ix]+np.arange(len(ix))-(count.cumsum()-count)[ix]
 assert (z.t<=z.q).all()
 z=z.join(u[['kind','team','x','y']].rename(columns={'x':'sx','y':'sy'}),on='handle')
 z['lane']=np.where(z.sx-z.sy<-12,0,np.where(z.sx-z.sy>12,2,1))
 return z
def prepare(row):
 m=row['match'];side=int(row['slot'])//5;sign=1-2*side
 path=OUT/m;dest=path/'seq.npz'
 if dest.exists() and dest.stat().st_mtime>os.path.getmtime(__file__):return
 def read(tag):return pd.read_parquet(path/(tag+'.parquet'))
 h=read('H');e=read('E');hist=read('O')
 hero=past(h,Q);money=past(e,Q)
 assert hero.side.eq(side+2).all() and (hero.pid==money.pid).mean()>.95
 xy=(hero[['x','y']].values-128)*128
 alive=(hero.hp>0).to_numpy() & ((Q-hero.t.to_numpy())<1.2)&(abs(xy).max(1)<9300)
 hr=hero.hp/hero.maxhp;mr=hero.mana/hero.maxmana
 feats={};add=lambda name,a:feats.update({name:np.asarray(a,np.float32)})
 add('side',np.full(len(Q),sign));add('time',(Q-600)/300)
 for period in (30,60):
  add('sin'+str(period),np.sin(2*np.pi*Q/period));add('cos'+str(period),np.cos(2*np.pi*Q/period))
 add('x',xy[:,0]/8000);add('y',xy[:,1]/8000)
 add('aligned_x',xy[:,0]*sign/8000);add('aligned_y',xy[:,1]*sign/8000)
 for i in [1,3,7,15]:
  dv=xy-(past(h,Q-i)[['x','y']].values-128)*128
  add('dx'+str(i),dv[:,0]/(350*i));add('dy'+str(i),dv[:,1]/(350*i))
 add('hp',hr);add('mana',mr);add('alive',alive);add('level',hero.level/12)
 add('damage',(hero.dmg_min+hero.bonus)/120);add('agi',hero.agi/70)
 add('nw',money.nw/7000);add('wallet',(money.reliable+money.unreliable)/2000)
 for sec in [3,12]:
  older=past(e,Q-sec)
  for k in ['lane','neutral']:add(k+str(sec),(money[k]-older[k])/150)
 inv=read('I');inv=inv[(inv.container=='H')&(inv.slot<6)]
 held=np.full((len(Q),6),'-',dtype=object)
 for j,bag in inv.groupby('slot'):
  bag=bag.sort_values('tick');idx=np.searchsorted(bag.t,Q,side='right')-1;ok=idx>=0
  held[ok,j]=bag.item.to_numpy()[idx[ok]]
 for item in ['bfury','power_treads','quelling_blade','pers','broadsword','claymore']:
  add(item,(held=='item_'+item).any(1))
 o=hist[(hist.controlled==1)&~hist.queued].drop_duplicates(['tick','order','target','ability','wx','wy']).sort_values('t')
 o=o.copy()
 o['label']=np.select([o.ability.eq('CDOTA_Ability_AntiMage_Blink')&o.order.eq(5),o.order.eq(4)&o['class'].str.contains('Creep_Lane|Creep_Siege'),o.order.eq(4)&o['class'].str.contains('Creep_Neutral'),o.order.isin([1,2,3]),o.order.isin([10,33])],[4,2,3,1,5],default=6)
 ot=o.t.values;oi=np.searchsorted(ot,Q,side='right')
 act=np.zeros(len(Q),dtype=int);mask=(oi<len(o))&(ot[oi.clip(max=len(o)-1)]<=Q+1)
 act[mask]=o.label.values[oi[mask]]
 for a in range(1,7):
  times=ot[o.label.values==a]
  add('last_'+str(a),(np.searchsorted(times,Q,side='right')-np.searchsorted(times,Q-1,side='right')).clip(0,4))
  if a==4:
   add('blink_age',np.minimum(15,Q-np.r_[-100,times][np.searchsorted(times,Q,side='right')])/15)
 # Auxiliary task uses the first lane/neutral gold increment in the next ten seconds.
 inc=e[['lane','neutral']].diff().fillna(0);future=[]
 for field in ['lane','neutral']:
  ts=e.t.values[inc[field].values>0]
  future.append(np.r_[ts,np.inf][np.searchsorted(ts,Q,side='right')]-Q)
 fut=np.stack(future,1);res=np.where(fut.min(1)>10,0,fut.argmin(1)+1)
 for tag,points,n in [('camp',CAMPS,4),('tower',TOWERS,2)]:
  dist,idx=cKDTree(points).query(xy,k=n)
  for j in range(n):
   for ax in range(2):add(tag+str(j)+'xy'[ax],(points[idx[:,j],ax]-xy[:,ax])/2500)
   add(tag+str(j)+'d',dist[:,j]/2500)
 z=entities(read)
 z=z[z.kind.isin(['L','S','N'])].copy()
 z['k']=np.where(z.kind=='N',2,(z.team!=side+2).astype(int))
 off=z.q.values-Q[0];delta=(z[['x','y']].values-128)*128-xy[off]
 z['dx']=delta[:,0];z['dy']=delta[:,1];z['dist']=np.linalg.norm(delta,axis=1)
 # A local range proxy, not true fog. No opposing hero coordinates or future camp states.
 z=z[(z.k==0)|((z.k==1)&(z.dist<=1250))|((z.k==2)&(z.dist<=850))].sort_values('dist')
 zone=np.full(len(Q),-1)
 def features(group,tag):
  i=group.q.to_numpy()-Q[0];near=group.drop_duplicates('q');ix=near.q.to_numpy()-Q[0]
  for field,scale in [('dx',1800),('dy',1800),('dist',2200),('hp',600)]:
   v=np.zeros(len(Q));v[ix]=near[field].values/scale;add(tag+field,v)
  for name,weight in [('count',np.ones(len(i))/5),('pool',group.hp.values/2200)]:
   add(tag+name,np.bincount(i,weights=weight,minlength=len(Q)))
 for j,tag in enumerate(['ally','enemy','wild']):
  sub=z[z.k==j];features(sub[sub.dist<=1450],tag)
  if j==0:
   for l in range(3):
    line=sub[sub.lane==l].copy()
    line['forward']=sign*(line.x+line.y)
    front=line.sort_values('forward',ascending=False).drop_duplicates('q')
    idx=front.q.to_numpy()-Q[0]
    for col in ['x','y']:
     val=np.zeros(len(Q));val[idx]=(front[col].values-128)/60;add('front'+str(l)+col,val)
 onlane=z[(z.k<2)&(z.dist<=1200)].drop_duplicates('q')
 zone[onlane.q.values-Q[0]]=np.where(onlane.lane==1,1,np.where(onlane.lane==2-2*side,0,2))
 # Mask dead, stale and respawn-spanning trajectories. Controls stay inside the same match.
 idx=np.arange(59,359)
 valid=np.lib.stride_tricks.sliding_window_view(alive,21).all(1)[idx]
 died=h.t[(h.hp<=0)].to_numpy()
 valid&=np.searchsorted(died,Q[idx]+20,side='right')==np.searchsorted(died,Q[idx],side='right')
 dx=xy[idx[:,None]+HZ]-xy[idx,None]
 X=np.stack(list(feats.values()),1)
 assert np.isfinite(X).all() and np.isfinite(dx).all(),m
 np.savez_compressed(dest,x=X[:359],names=list(feats),y=dx.astype('f'),valid=valid,res=res[idx],act=act[idx],zone=zone[idx],orders=((hist.t>=600)&(hist.t<900)).sum(),t=Q[idx])
if __name__=='__main__':
 work=rows()
 with ThreadPoolExecutor(3) as ex:
  for r,f in [(r,ex.submit(prepare,r)) for r in work if (OUT/r['match']/'done').exists()]:
   try:f.result()
   except Exception as err:print('ERR',r['match'],repr(err),flush=True)
 print('ready',len(list(OUT.glob('*/seq.npz'))))

