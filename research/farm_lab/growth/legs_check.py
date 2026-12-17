import pandas as pd
from pathlib import Path
o=Path(__file__).parent/'oracle'
df=pd.read_csv(o/'legs.csv')
h=df[(df.match>0)&df.same]
a=df[df.match<0].copy()
for i,r in a.iterrows():
 g=h[(h.pair==r.pair)&(abs(h.d-r.d)<=350)]
 if not len(g):continue
 a.loc[i,'count']=len(g)
 a.loc[i,'ref']=g.gap.median()
 a.loc[i,'rate']=g.cast.mean()
 a.loc[i,'excess']=r.gap-g.gap.median()
 m=h[(h.route==r.route)&(abs(h.d-r.d)<=500)]
 if 'X' not in r.route and len(m):
  a.loc[i,'exact_n']=len(m)
  a.loc[i,'exact']=m.gap.median()
a.to_csv(o/'legs_check.csv',index=False)
for mid,g in a.groupby('match'):
 print(mid,g.groupby('k').n.agg(['sum','size']))
 print(g[['s','route','gap','d','blink','count','ref','excess','exact_n','exact']].sort_values('excess',ascending=False).round(1).head(12).to_string(index=False))
 print(g.groupby(['pair','cast'])[['gap','ref','excess','rate']].agg(['size','mean']).round(2))
 print(g[g.same==True].groupby('pair')[['gap','ref','excess','rate']].mean().round(2))

