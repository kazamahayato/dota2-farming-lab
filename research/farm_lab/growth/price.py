import pandas as pd,numpy as np
from pathlib import Path
b=Path(__file__).resolve().parent
o=b/'oracle';root=b.parents[1]/'local'
sites=pd.read_csv(o/'sites.csv')
pts=sites[['x','y']].values
hp=pd.concat([pd.read_parquet(p,columns=['name','maxhp']) for p in list((root/'farm_extract').glob('*/U.parquet'))[:15]]).groupby('name').maxhp.median().to_dict()
q=pd.read_csv(b/'kills20.csv')
meta=pd.read_csv(b.parent/'route_bc/splits.csv').set_index('match')
out=[]
for mid,g in q.groupby('match'):
 path=root/'benchPrice'/f'{mid}.txt'
 if not path.exists():continue
 own='badguys' if meta.loc[mid,'side']==1 else 'goodguys'
 bf=g.bf.iloc[0];bf=bf if pd.notna(bf) else 2000
 quiet=set(g[g.quiet].t)
 e=np.array([l.split()[1:] for l in (root/'bench20'/path.name).read_text().splitlines() if l.startswith('E ')],float)
 e=e[np.argsort(e[:,1],kind='stable')]
 def money(t):return e[np.searchsorted(e[:,1],t,side='right')-1]
 r=None
 for line in path.read_text().splitlines():
  if not line.startswith('K '):continue
  _,t,name,ill,kill,x,y,v,hpnow=line.split()
  if ill=='true' or own in name:continue
  t=float(t);p=np.array([float(x),float(y)])
  lane='neutral_' not in name
  if r is None or lane!=r['lane'] or t-r['end']>(5 if lane else 3) or np.hypot(*(p-start))>(1150 if lane else 850):
   start=p
   d=np.linalg.norm(pts-p,axis=1)
   r=dict(match=mid,t=t,end=t,x=p[0],y=p[1],lane=lane,site='L' if lane else sites.site[d.argmin()] if min(d)<700 else 'X',n=0,damage=0,maxhp=0,bf=bf,post=t>=bf,quiet=int(t//60)*60 in quiet,swings=0,first=name[17:])
   out.append(r);last=-1
  r['end']=t
  if kill=='true':
   r['n']+=1;r['maxhp']+=hp.get(name,np.nan)
  else:
   r['damage']+=int(v)
   if t-last>.15:r['swings']+=1;last=t
 for r in reversed(out):
  if r['match']!=mid:break
  delta=money(r['end']+.55)-money(r['t']-.11)
  r['gold']=delta[10 if r['lane'] else 11]
  r['lh']=delta[12]
  r['sec']=r['end']-r['t']+.65
a=pd.DataFrame(out)
a=a[(a.t>=600)&(a.end<1200)&~((a.t<a.bf)&(a.end>=a.bf))]
a.to_csv(o/'events.csv',index=False)
s=a[(a.n>=2)&(a.n==a.lh)&(a.gold>0)&(a.damage>0)&(a.maxhp>0)&(a.sec<=30)&(~a.lane|a.n.eq(4))].copy()
s['key']=s.site
s.loc[s.lane,'key']='L'
def summary(g):
 return pd.Series(dict(num=len(g),k=g.n.mean(),hp=g.maxhp.mean(),work=g.damage.mean(),gold=g.gold.mean(),sec=g.sec.mean(),per1000=1000*g.gold.sum()/g.maxhp.sum(),dps=g.damage.sum()/g.sec.sum(),gps=g.gold.sum()/g.sec.sum(),median=g.sec.median()))
z=s.groupby(['post','key']).apply(summary,include_groups=False).reset_index()
z.to_csv(o/'value.csv',index=False)
s.to_csv(o/'clean.csv',index=False)
print('matches',a.match.nunique(),'accepted',len(s),len(a));print(z.round(1).to_string(index=False))
print(s.groupby(['post','lane']).apply(summary,include_groups=False).round(1))
print('missing',a.maxhp.isna().mean())

