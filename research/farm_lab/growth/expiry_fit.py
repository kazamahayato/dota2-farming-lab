from pathlib import Path
import pandas as pd,numpy as np
b=Path(__file__).resolve().parent
meta=pd.read_csv(b.parent/'route_bc/splits.csv')
data=[]
for m in meta[meta['rank']=='冠绝'].itertuples():
 p=b.parents[1]/'local/route_bc'/str(m.match)
 if not (p/'P.parquet').exists():continue
 u=pd.read_parquet(p/'U.parquet')
 f=pd.read_parquet(p/'P.parquet')
 h=pd.read_parquet(p/'H.parquet').sort_values('t')
 f=f[(f.t>=595)&(f.t<=1200)&f.handle.isin(u[(u.kind=='L')&(u.team==3-m.side)].handle)].sort_values('t')
 if not len(f):continue
 end=f[f.hp<=0].groupby('handle').t.min()
 last=f.groupby('handle').t.max()
 f=f[f.hp>0].copy()
 f['follow']=f.handle.map(last)-f.t
 f['ttl']=f.handle.map(end)-f.t
 f['hurt']=f.hp<f.maxhp
 f['bucket']=(f.t//.4).astype(int)
 f=f.drop_duplicates(['bucket','handle'],keep='last')
 g=f.groupby('handle')
 dt=g.t.diff()
 f['dps']=(-g.hp.diff()/dt).clip(lower=0).fillna(0)
 f['dps']=f.groupby('handle').dps.transform(lambda x:x.ewm(alpha=.22,adjust=False).mean())
 f=f[(f.t>=600)&f.hurt&(f.ttl.gt(0)|f.ttl.isna())].copy()
 ix=np.searchsorted(h.t,f.t,side='right')-1
 distance=np.hypot(f.x-h.x.values[ix],f.y-h.y.values[ix])*128
 f=f[(distance>=1400)&(ix>=0)].drop_duplicates(['handle','bucket'])
 f['match']=m.match;f['split']=m.split
 data.append(f[['match','split','t','handle','hp','dps','ttl','follow']])
a=pd.concat(data)
a.to_csv(b/'oracle/expiry_replay.csv',index=False)
print(a.groupby('split').agg({'match':'nunique','handle':'size','ttl':'median'}))
print(a.groupby([pd.cut(a.hp,[0,150,300,450,600,1000]),pd.cut(a.dps,[-1,10,40,100,1000])],observed=True).ttl.agg(['size','median']))

