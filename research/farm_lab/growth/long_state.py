from long_ranges import *
from blind_route import site,cfg,out
cols['A']='t name actor illusion dmg hp x y'
def st(m):
 data(m,True)
 p,u,d=[pd.read_parquet(cache/(m+'.fulldata')/(k+'.parquet')) for k in 'PUD']
 def frame(t):
  obs=p[p.t<=t].drop_duplicates('handle',keep='last')
  obs=obs[(obs.life==0)&(obs.hp>0)&~obs.handle.isin(d[d.t<=t].handle)]
  obs=obs.merge(u[u.t<=t].drop_duplicates('handle',keep='last')[['handle','kind','team','name','gold_min','gold_max']],on='handle')
  obs.x=(obs.x-128)*128;obs.y=(obs.y-128)*128
  obs['camp']=[site(x,y) if k=='N' else 'L' for x,y,k in zip(obs.x,obs.y,obs.kind)]
  obs['val']=(obs.gold_min+obs.gold_max)/2
  return obs
 return frame
def resources(m,starts):
 frame=st(m)
 rows=[]
 for t in starts:
  f=frame(t)
  n=f[(f.kind=='N')&(f.camp!='?')];lane=f[f.kind.isin(['L','S'])&(f.team==2)&((f.x<-5200)&(f.y>-4700)|(f.y>4850)&(f.x<4300))]
  rows.append(dict(match=m,t=t,sites=''.join(sorted(n.camp.unique())),n=len(n),hp=n.hp.sum(),value=n.val.sum(),front=len(lane),lx=lane.x.max(),ly=lane.y.max(),**n.groupby('camp').val.sum().to_dict()))
 return pd.DataFrame(rows)
if __name__=='__main__':
 for m in ['9145888318','9147046504']:
  print(resources(m,[1607,1640,1647,1667,1681,1741,1801]).round().to_string(index=False))
