from pathlib import Path
import numpy as np,pandas as pd
b=Path(__file__).resolve().parent
v=pd.read_csv(b/'audit_visits.csv')
q=pd.read_csv(b/'audit_minutes.csv')
sites=[(-4900,4030),(-4000,4870),(-6260,7725),(-4195,8000),(-2610,4000)]
d=np.array([np.hypot(v.x-x,v.y-y) for x,y in sites])
v['site']=np.where(d.min(0)<650,d.argmin(0),-1)
v=v.sort_values(['match','start'])
print(v.groupby('site').agg(count=('n','size'),kills=('n','sum'),seconds=('sec','sum'),mean=('sec','mean'),k=('n','mean')))
for mask in [v.site.isin([0,1]),v.site>=0,v.site>=-1]:
 w=v[mask][['match','minute']].drop_duplicates()
 g=v.merge(w)
 a=g.groupby(['match','minute']).agg(kills=('n','sum'),starts=('n','size'),sec=('sec','sum'),outside=('site',lambda x:(x>1).any()),distinct=('site','nunique'))
 print(len(a),a.mean())
print(v[v.site>=0].groupby(['site','n']).agg(N=('n','size'),sec=('sec','mean'),sw=('sw','mean')).round(2))
rows=[]
for _,g in v.groupby('match'):
 for r,t in zip(g.itertuples(),list(g.itertuples())[1:]):
  if r.site<0 or r.site==t.site or t.minute!=r.minute:continue
  rows.append(dict(frm=r.site,to=t.site,gap=t.start-r.end,dist=np.hypot(t.x-r.x,t.y-r.y)))
z=pd.DataFrame(rows)
print(z.groupby(['frm','to']).agg(n=('gap','size'),gap=('gap','median'),distance=('dist','median')).round(1))
v.to_csv(b/'audit_sites.csv',index=False)
