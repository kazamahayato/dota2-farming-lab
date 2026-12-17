import pandas as pd,numpy as np,json
from pathlib import Path
base=Path('../../local')
out=[]
def dist(d,x,y):return np.hypot(d.x-x,d.y-y)
for m,rank,side,*_ in pd.read_csv('../route_bc/splits.csv').values:
 m=str(m);root=base/'same_wave'/m
 if not (root/'done').exists():continue
 def read(k,r='same_wave'):return pd.read_parquet(base/r/m/(k+'.parquet'))
 u=read('U');h=read('H').set_index('f');p=read('P');q=read('H','route_bc');o=read('O','route_bc');i=read('I','route_bc');e=read('E','route_bc')
 assert p.slot.nunique()==9
 a=u[(u.kind<=2)&(u.hp>0)&(u.f>=18000)&(u.f<=27000)]
 g=a.groupby('f').agg(n=('hp','size'),s=('kind','sum'),hp=('hp','sum'),mx=('mx','sum'),age=('age','min'))
 g=g[(g.n==8)&(g.s==12)&(g.hp==g.mx)&(g.age>3)]
 a=a[a.f.isin(g.index)]
 dead=u[u.hp==0].groupby('handle').f.min()
 seen=set()
 for f,b in reversed(list(a.groupby('f'))):
  r=b[b.kind==1];w=b[b.kind==2];ids=tuple(r.handle)
  if ids in seen or h.loc[f].age<1:continue
  d=np.linalg.norm(r[['x','y']].values[:,None]-w[['x','y']].values,axis=2).min()
  if d>550 or d<240:continue
  x,y=b.x.mean(),b.y.mean()
  if dist(b,x,y).max()>950:continue
  seen.add(ids)
  end=dead.reindex(ids)
  if end.isna().any():continue
  j=int(end.max());t=h.loc[f].t;stop=h.loc[j].t
  if stop-t>30:continue
  trail=h.loc[f:j];near=p[p.f.between(f,j)];tower=u[(u.kind==4)&(u.hp>0)&u.f.between(f,j)]
  enemies=u[(u.hp>0)&u.f.between(f,j)&u.handle.isin(ids)]
  def prox(df):
   if not len(df):return 99999
   z=df.merge(enemies[['f','x','y']],on='f',suffixes=('','1'));return int(min(dist(z,z.x1,z.y1).min(),dist(df,trail.loc[df.f].x.values,trail.loc[df.f].y.values).min()))
  hero=prox(near);tw=prox(tower)
  l=o[o.t.between(t,stop)&(o.order==5)]
  lh=e[e.t<=stop+.35].iloc[-1].lh-e[e.t<t].iloc[-1].lh
  it=i[(i.t<=t)&(i.container=='H')].drop_duplicates('slot',keep='last');it=it[(it['slot'].isin([0,1,2,3,4,5,16,17]))&(it['item']!='-')]
  hero0=q[q.t<=t].iloc[-1]
  move=dist(trail,trail.x.shift(),trail.y.shift())
  print(m,rank,side,round(t,1),round(stop-t,1),lh,hero,tw,round(d),round(dist(h.loc[f],x,y)),int(move.max()),len(l),flush=True)
  out.append(dict(match=m,rank=rank,side=side,f=f,t=t,sec=stop-t,lh=int(lh),near=hero,tower=tw,gap=d,move=move.sum(),jump=move.max(),end=trail.iloc[-1][['x','y']].tolist(),hero=h.loc[f].to_dict(),attr=hero0.to_dict(),items=dict(zip(it.slot,it['item'])),units=b.to_dict('records'),orders=l.ability.tolist()))
Path('all.json').write_text(json.dumps(out,ensure_ascii=False,default=lambda x:x.item()),encoding='utf8')

