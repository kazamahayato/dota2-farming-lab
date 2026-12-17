from pathlib import Path
import pandas as pd,numpy as np,math,json
o=Path(__file__).resolve().parent/'oracle'
cfg=json.loads((o/'hp.json').read_text())
q=pd.read_csv(o/'batch_minutes.csv')
e=pd.read_csv(o/'events.csv')
k=pd.read_csv(o/'batch_kills.csv')
def travel(p1,p2,ready):
 d=round(math.dist(p1,p2)*1.1)
 walk=math.ceil(max(0,d-140)/335)
 yield walk,0
 if d-ready*335>500:
  cast=ready+math.ceil(.35+max(0,d-ready*335-140-960)/335)
  if cast<walk:yield cast,ready+6
def run(g,mode,t,window=False):
 paths=[(0,0,[],0)]
 prev=None
 for i,a in enumerate(g):
  j=ord(a['site'])-65
  pos=(a['x'],a['y']) if mode=='exact' or mode=='moving' and j==11 else (cfg['X'][j],cfg['Y'][j])
  new=[]
  for now,ready,h,l in paths:
   for move,cd in (travel(prev,pos,ready) if prev else [(0,0)]):
    at=now+move
    if window and j==11:
     at=max(at,30*l)
     if l>=2 or at>30*l+12:continue
    cost=cfg['Late' if t>=1020 else 'Post'][j]
    new.append((at+cost,max(0,now+cd-at-cost),h+[(move,cost,at,at+cost)],l+(j==11)))
  if not new:return np.nan,[]
  paths=sorted(new,key=lambda a:a[0])[:128]
  prev=pos
 return paths[0][0],paths[0][2]
out=[];legs=[]
for a in q[q.ok].itertuples():
 c=k[(k.match==a.match)&(k.t>=a.t-.1)&(k.t<a.t+59.9)]
 f=e[(e.match==a.match)&(e.end>=a.t-.1)&(e.t<a.t+60)&(e.n>0)].sort_values('t')
 g=[];matched=0;paid=0;last=0
 for z in f.itertuples():
  u=c[(c.t>=z.t-.01)&(c.t<=z.end+.01)]
  if not z.lane and not len(u):continue
  site='L' if z.lane else u.site.iloc[0]
  valid=z.t-.65>=a.t and z.end<a.t+60 and z.gold>0 and z.lh==z.n and (z.lane or (len(u)==z.n and u.site.nunique()==1 and u.gold.sum()==z.gold and u.birth.round().nunique()==1))
  j=ord(site)-65
  dur=cfg['Late' if a.t>=1020 else 'Post'][j] if j<=11 else np.nan
  gap=z.t-.65-last if last else 0
  last=z.end
  y=dict(match=a.match,minute=a.t,win=a.win,outside=a.outside,site=site,x=z.x,y=z.y,start=z.t-.65,end=z.end,n=z.n,gold=z.gold,valid=valid,sec=z.sec,gap=gap,model_sec=dur,delta=dur-z.sec,nominal=cfg['G'][j] if j<=11 else np.nan,full=len(u)==u.batch_size.iloc[0] if len(u) and not z.lane else False)
  g.append(y);legs.append(y)
  if valid:matched+=z.n;paid+=z.gold
 if not g:continue
 full=matched==a.lh and paid==a.income and all(y['valid'] for y in g)
 res=dict(match=a.match,minute=a.t,win=a.win,outside=a.outside,L=a.L,N=a.N,path=''.join(y['site'] for y in g),income=a.income,ref=a.ref,diff=a.diff,complete=full,inside=all(y['y']+.25385*(y['x']+5805)>=3946 for y in g),actual=g[-1]['end']-g[0]['start'],clear=sum(y['sec'] for y in g),gap=sum(y['gap'] for y in g))
 if 'X' not in res['path']:
  for mode in ['fixed','moving','exact','windows']:
   elapsed,h=run(g,mode,a.t,mode=='windows')
   res[mode]=elapsed
   for y,(move,cost,start,end) in zip(g,h):y[mode+'_move']=move;y[mode+'_end']=end
  res['projected_clear']=sum(y['model_sec'] for y in g)
  res['projected_gold']=sum(y['nominal'] for y in g)
  res['clear_error']=res['projected_clear']-res['clear']
  res['travel_error']=res['exact']-res['projected_clear']-res['gap']
 out.append(res)
r=pd.DataFrame(out)
r.to_csv(o/'route_trials.csv',index=False)
v=pd.DataFrame(legs);v.to_csv(o/'route_legs.csv',index=False)
d=r[r.win&(r.outside==0)]
print(d[['match','minute','path','complete','inside','actual','clear_error','travel_error','fixed','moving','exact','windows','projected_gold','income']].round(1).to_string(index=False))
print(d[d.complete].mean(numeric_only=True).round(2))
for m in [v[v.win],v[~v.win]]:
 w=m[m.valid&m.full&m.model_sec.notna()]
 print('complete camps',len(w),w[['sec','model_sec','delta','gold','nominal']].mean().round(2))
print(q[q.ok&(q.outside==0)&(q.L<=8)][['income','ref','diff']].describe())

