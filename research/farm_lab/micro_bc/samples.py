"""Causal observation table. Only labels use later events. Distances in game units."""
from extract_micro import HERE,BASE,OUT,rows
import numpy as np,pandas as pd,concurrent.futures as cf
FEATURES='d hp mx armor reach fraction near extra count facing closing loss6 loss15 loss30 damage agi age bat axe fury treads margin'.split()
def before(f,at,lag=0):
 return np.searchsorted(f,at-lag,side='right')-1
def make(r):
 m=r['match']; path=OUT/m
 h,u,a=[pd.read_parquet(path/(x+'.parquet')) for x in 'HUA']
 o,i,e=[pd.read_parquet(BASE/'route_bc'/m/(x+'.parquet')).sort_values('tick',kind='stable') for x in 'OIE']
 assert h.f.is_monotonic_increasing and h.f.is_unique
 h['damage']=(h.lo+h.hi)/2+h.bonus
 h['age']=h.age.clip(0,3)
 for col,item in [('axe','item_quelling_blade'),('fury','item_bfury'),('treads','item_power_treads')]:
  active=np.zeros(len(h),bool)
  for _,g in i[(i.container=='H')&i.slot.between(0,5)].groupby('slot'):
   g=g.sort_values('t',kind='stable')
   j=before(g.t.values,h.t.values)
   active|=(j>=0)&(g.item.values[j]==item)
  h[col]=active.astype(int)
 u=u[u.kind.isin([1,3])][['f','handle','id','kind','hp','mx','armor','reach','x','y']].merge(h[['f','x','y','yaw','damage','age','agi','bat','axe','fury','treads']].rename(columns={'x':'hx','y':'hy'}),on='f',validate='many_to_one')
 u['d']=np.hypot(u.x-u.hx,u.y-u.hy)
 u['facing']=np.cos(np.arctan2(u.y-u.hy,u.x-u.hx)-np.deg2rad(u.yaw))
 assert not u.duplicated(['f','id']).any()
 key=u.handle.values*100000+u.f.values
 assert (np.diff(key)>0).all()
 for lag in [1,6,15,30]:
  j=before(key,key,lag)
  ok=(key-key[j]<=lag+2)&(j>=0)
  delta=np.where(ok,u.hp.values[j]-u.hp.values,0)
  if lag==1:u['drop']=delta
  else:u['loss'+str(lag)]=np.maximum(0,delta)
  if lag==6:u['closing']=np.where(ok,u.d.values[j]-u.d.values,0)
 # Align direct hits using life changes. Reject ambiguous simultaneous deaths.
 a=a[(a.inf=='dota_unknown')&a.t.between(600,900,inclusive='left')].copy()
 a['kind']=np.select([a.name.str.startswith('npc_dota_neutral'),a.name.str.contains('badguys' if int(r['side'])==0 else 'goodguys')],[3,1],default=0)
 a=a[a.kind>0].copy()
 a['impact']=(a.t*30).round().astype(int)
 delta=u[(u['drop']>0)&(u.d<=350)][['f','kind','hp','drop','handle','d']]
 at=pd.concat([a.assign(f=a.impact+k) for k in range(-1,5)]).merge(delta,on=['kind','f'])
 at=at[(at.left==at.hp)&((at['drop']-at.dmg).abs()<=4)].copy()
 at['diff']=at.f-at.impact
 at=at[~at.duplicated('impact',keep=False)].sort_values('impact').copy()
 at['paid']=False
 for kind,col in [(1,'lane'),(3,'neutral')]:
  t=e.loc[e[col].diff()>0,'t'].values
  if len(t):
   at.loc[(at.kind==kind)&(at.left==0),'paid']=np.min(abs(at.t.values[:,None]-t),axis=1)[(at.kind==kind)&(at.left==0)]<=.20
 at.to_parquet(path/'hits.parquet',index=False)
 # Align the first fresh click of a burst to a strictly preceding snapshot.
 o=o[(o.controlled==1)&(~o.queued.astype(bool))].drop_duplicates('tick',keep='last')
 o=o[(o.order==4)&((o.target!=o.target.shift())|(o.order.shift()!=4)|(o.t.diff()>.35))].copy()
 j=before(h.f.values,np.rint(o.t.values*30),1)
 o['f']=h.f.values[j]
 o=o[(j>=0)&(o.t*30-o.f<3.6)].drop_duplicates('f',keep='last')
 u=u[(u.hp>0)&(u.mx>0)&(u.d<=950)&u.f.between(18000,26999)].copy()
 u['click']=u.id==u.f.map(o.set_index('f').target)
 g=u.groupby(['f','kind'],sort=False)
 u['count']=g.hp.transform('size')
 u['near']=u.d-g.d.transform('min')
 u['extra']=u.hp-g.hp.transform('min')
 u['fraction']=u.hp/u.mx
 u['margin']=u.hp-u.damage
 u['ranked']=g.click.transform('max')&(u['count']>1)
 # Match future hits by handle; no future fields in FEATURES.
 k=u.handle.values*100000+u.f.values
 at=at.sort_values(['handle','impact'])
 if len(at):
  b=(at.handle*100000+at.impact).values
  j=np.searchsorted(b,k).clip(max=len(b)-1)
  u['lead']=np.where((b[j]-k>=0)&(b[j]-k<60),b[j]-k,99)
  u['kill']=(u.lead<60)&(at.left.values[j]==0)
  u['paid']=(u.lead<60)&at.paid.values[j]
 else:u['lead']=99;u['kill']=False;u['paid']=False
 u['imminent']=u.lead.between(5,10)
 u['anchor']=False
 z=u[u.lead.between(7,9)].copy()
 z['event']=z.f+z.lead
 u.loc[z.drop_duplicates('event',keep='last').index,'anchor']=True
 u=u.copy()
 u['game']=int(m)
 u[['game','f','id','handle','kind','x','y','hx','hy','ranked','click','lead','kill','paid','imminent','anchor']+FEATURES].to_parquet(path/'samples.parquet',index=False)
 return [m,r['split'],len(a),len(at),sum(at.left==0),at.paid.sum(),u.anchor.sum(),u.ranked.sum(),len(u)]
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:
  log=pd.DataFrame(ex.map(make,rows()),columns='game split direct matched lethal paid anchor ranked rows'.split())
  log.to_csv(HERE/'coverage.csv',index=False)
  print(log.groupby('split').sum(numeric_only=True))


