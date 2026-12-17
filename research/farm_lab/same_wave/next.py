import pandas as pd,numpy as np
from pathlib import Path
base=Path('../../local')
a=pd.read_csv('paired.csv',dtype={'match':str})
rows=[]
for (m,t),g in a[a.valid].groupby(['match','start']):
 stop=t+g.human_sec.iloc[0]
 root=base/'same_wave'/m
 h=pd.read_parquet(root/'H.parquet')
 k=pd.read_parquet(root/'A.parquet')
 k=k[k.name.str.contains('neutral')&k.t.between(stop,stop+30)]
 if not len(k):continue
 at=k.t.iloc[0];p=h.iloc[(h.t-at).abs().argmin()]
 segment=h[h.t.between(stop-.01,at+.01)]
 blinks=sum(np.hypot(segment.x.diff(),segment.y.diff())>100)
 d1=np.hypot(g.human_x-p.x,g.human_y-p.y).mean()
 d2=np.hypot(g.ai_x-p.x,g.ai_y-p.y).mean()
 rows.append(dict(match=m,t=t,delay=at-stop,x=p.x,y=p.y,jumps=blinks,human=d1,ai=d2,extra=d2-d1))
z=pd.DataFrame(rows)
print(z.round(1).to_string(index=False))
z.to_csv('next.csv',index=False,float_format='%.2f')
