import pandas as pd,numpy as np
from pathlib import Path
b=Path(__file__).resolve().parent;o=b/'oracle';root=b.parents[1]/'local'
df=pd.read_csv(o/'legs.csv')
rows=[]
for mid,g in df[(df.match>0)&df.same].groupby('match'):
 path=root/'route_bc'/str(mid)/'H.parquet'
 if not path.exists():continue
 h=pd.read_parquet(path).sort_values('t')
 h['step']=np.hypot(h.x.diff(),h.y.diff())*128
 h['dt']=h.t.diff()
 for line in (root/'benchLegs'/f'{mid}.txt').read_text().splitlines():
  t=float(line.split()[1])
  leg=g[(g.start<t)&(g.s>=t)]
  if len(leg)!=1:continue
  f=h[(h.t>=t-.1)&(h.t<t+.35)&(h.dt<=.27)]
  if f.empty or f.step.max()<400:continue
  r=leg.iloc[0]
  rows.append(dict(match=mid,pair=r.pair,t=t,step=f.step.max(),d=r.d,gap=r.gap,delay=t-r.start))
a=pd.DataFrame(rows)
a.to_csv(o/'legs_blink.csv',index=False)
print(a.match.nunique(),len(a),a.step.describe(),(a.step>1050).mean())
print(a.groupby('pair')[['step','delay']].median())
