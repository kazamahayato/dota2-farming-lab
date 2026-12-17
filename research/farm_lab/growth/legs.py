from pathlib import Path
import pandas as pd, numpy as np
from math import dist
b=Path(__file__).resolve().parent
o=b/'oracle'; root=b.parents[1]/'local'
q=pd.read_csv(o/'compare_control.csv')
q=q[q.ok & (q.t>=840)&(q.t<1200)].copy()
q['close']=(abs(q.nw10-4519)<=500)&(abs(q.level10-7)<=1)&(abs(q.bf-790)<=60)
meta=pd.read_csv(b.parent/'route_bc/splits.csv').set_index('match')
sites=pd.read_csv(o/'sites.csv')
def site(r):
 if r['k']=='L':return 'L'
 d=np.hypot(sites.x-r['x'],sites.y-r['y'])
 return sites.site[d.idxmin()] if d.min()<700 else 'X'
def human(mid):
 own='badguys' if meta.loc[mid,'side']==1 else 'goodguys'
 bl=[float(l.split()[1]) for l in (root/'benchLegs'/f'{mid}.txt').read_text().splitlines() if l.startswith('B ')]
 v=[];r=None
 for line in (root/'benchPrice'/f'{mid}.txt').read_text().splitlines():
  if not line.startswith('K '): continue
  _,t,name,ill,kill,x,y,_,_=line.split()
  if ill=='true' or own in name:continue
  t=float(t);p=float(x),float(y)
  k='N' if 'neutral_' in name else 'L'
  if not r or k!=r['k'] or t-r['end']>(5 if k=='L' else 3) or dist(p,start)>(1150 if k=='L' else 850):
   start=p
   r=dict(k=k,s=t,x=p[0],y=p[1],n=0)
   v.append(r)
  r['end']=t
  if kill=='true':
   r['n']+=1;r.setdefault('f',t);r['l']=t;r['last']=p
 v=[r for r in v if r['n']]
 for a,r in zip(v,v[1:]):
  r['d']=dist(a['last'],(r['x'],r['y']))
  r['blink']=sum(a['l']<t<=r['s'] for t in bl)
 return v
def ai(path):
 v=[]
 for word in path.read_text(encoding='utf-8-sig').split():
  s,f,l,n,x,y,d,blink,h=map(int,word[1:].split('/'))
  assert s<=f<=l and (not v or v[-1]['l']<=s/10)
  v.append(dict(k=word[0],s=s/10,f=f/10,l=l/10,n=n,x=x*10,y=y*10,d=d,blink=blink,pulls=h))
 return v
rows=[]
def record(mid,v):
 for i,r in enumerate(v):
  r.update(match=mid,t=int(r['s']//60)*60,site=site(r),clear=r['l']-r['s'])
  if i:
   a=v[i-1]
   r.update(prev_x=a['x'],prev_y=a['y'],prev_end_x=a.get('last',(None,None))[0],prev_end_y=a.get('last',(None,None))[1],pair=a['k']+r['k'],route=a['site']+r['site'],gap=r['s']-a['l'],pay=r['f']-a['l'],same=a['l']//60==r['s']//60,cast=int(r['blink']>0),start=a['l'])
  rows.append(r)
for mid in q.match.unique():record(mid,human(mid))
for path in sorted(o.glob('legs_run*.txt')):record(-int(path.stem[8:]),ai(path))
df=pd.DataFrame(rows).merge(q[['match','t','outside','close','income']],on=['match','t'],how='left')
df=df[df.income.notna()|((df.match<0)&(df.t>=840))]
df.to_csv(o/'legs.csv',index=False)
print('minutes, matches',len(q),q.match.nunique())
for label,g in [('all',q),('half',q[q.outside==0]),('close',q[q.close])]:
 print(label,len(g),g[['L','N','lane','neutral','income']].mean().round(1).to_dict())
for label,g in [('all',df[df.match>0]),('half',df[df.outside==0]),('close',df[df.close==True]),('AI',df[df.match<0])]:
 a=g[g.same==True]
 print(label,len(g),len(a))
 print(a.groupby('pair').agg(count=('gap','size'),gap=('gap','mean'),median=('gap','median'),pay=('pay','mean'),distance=('d','mean'),blink=('cast','mean')).round(2))
 if label=='AI' and len(g):
  print(g[['s','route','n','clear','gap','d','blink','pulls']].round(1).to_string(index=False))

