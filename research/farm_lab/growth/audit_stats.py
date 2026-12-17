from pathlib import Path
import pandas as pd, numpy as np
b=Path(__file__).resolve().parent
a=pd.read_csv(b/'kills20.csv')
q=a[a.quiet&(a.share==1)].copy()
rows=[]
for m,g in q.groupby('match'):
 r=None
 for l in (b.parents[1]/'local/benchAudit'/f'{m}.txt').read_text().splitlines():
  if not l.startswith('K '):continue
  _,t,u,i,d,x,y,v=l.split()
  if i=='true':continue
  t,x,y=map(float,[t,x,y])
  if not r or t-r['end']>3 or np.hypot(x-r['x'],y-r['y'])>850:
   r=dict(match=m,start=t,end=t,x=x,y=y,n=0,h=0,sw=0,prev=-1,name=u[17:],times=[])
   rows.append(r)
  r['end']=t
  if d=='true':r['n']+=1;r['times'].append(t)
  else:
   r['h']+=1
   if t-r['prev']>.15:r['sw']+=1;r['prev']=t
f=pd.DataFrame(rows)
f['sec']=f.end-f.start
f['zone']=((f.x+5805)*.25385+f.y-3946>60)&(f.x< -2400)&(f.y> -2150)
for j,w in q.iterrows():
 g=f[(f.match==w.match)&(f.end>=w.t)&(f.start<w.t+60)]
 q.loc[j,'sec']=(g.end.clip(upper=w.t+60)-g.start.clip(lower=w.t)).sum()
 q.loc[j,'kills']=sum(w.t<=t<w.t+60 for li in g.times for t in li)
 q.loc[j,'starts']=(g.start>=w.t).sum()
 q.loc[j,'zonekills']=sum(w.t<=t<w.t+60 for li in g[g.zone].times for t in li)
 f.loc[g[g.start>=w.t].index,'minute']=w.t
q.to_csv(b/'audit_minutes.csv',index=False)
f=f[f.minute.notna()].copy()
f.to_csv(b/'audit_visits.csv',index=False)
for d in [q,q[q.L.between(7,8)],q[q.L>0],q[q.zonekills>0]]:
 print(len(d),d[['L','N','kills','starts','sec','zonekills']].mean().round(2).to_dict(),d.kills.sum()/d.sec.sum())
for d in [f,f[f.zone],f[f.n==3]]:
 print(len(d),d[['sec','n','h','sw']].mean().round(2).to_dict(),d.h.sum()/d.sw.sum())
print(f[f.zone][['x','y','sec','n','sw','h','name']].round(1).to_string(index=False)[:1100])
