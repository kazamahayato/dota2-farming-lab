from pathlib import Path
import sys
import pandas as pd,numpy as np
b=Path(__file__).resolve().parent
a=pd.read_csv(b/'audit_ai.txt',sep=r'\s+',names=['start','x','y','sec','n'])
bf=float(sys.argv[1])
m=(1200-bf)/60
s=[(-4900,4030),(-4000,4870),(-6260,7725),(-4195,8000),(-2610,4000)]
d=np.array([np.hypot(a.x-x,a.y-y) for x,y in s])
a['site']=np.where(d.min(0)<650,d.argmin(0),-1)
v=pd.read_csv(b/'audit_sites.csv')
q=pd.read_csv(b/'audit_minutes.csv')
print('AI',len(a),a.n.sum(),a.sec.sum(),a.n.sum()/m,len(a)/m,a.sec.sum()/m,a.n.sum()/a.sec.sum())
print(a.groupby(['site','n']).sec.agg(['size','mean']))
g=v[v.site>=0].groupby(['site','n']).sec.agg(['size','mean'])
p=a.merge(g,on=['site','n'])
print('Same camps and kills',len(p),p.sec.sum(),p['mean'].sum(),p.sec.mean(),p['mean'].mean())
print(a.assign(gap=a.start-a.start.shift()-a.sec.shift()).round(2))
for w in [q,q[q.L.between(7,8)],q[q.L>0]]:
 t1=a.sec.sum()/m;t2=w.sec.mean()
 k1=a.n.sum()/a.sec.sum();k2=w.kills.sum()/w.sec.sum()
 print('Time and intensity decomposition',len(w),(t2-t1)*(k1+k2)/2,(k2-k1)*(t1+t2)/2)
 print('Frequency and yield decomposition', (w.starts.mean()-len(a)/m)*(w.kills.sum()/w.starts.sum()+a.n.mean())/2,(w.kills.sum()/w.starts.sum()-a.n.mean())*(len(a)/m+w.starts.mean())/2)
print('A1 penalties from home and two camps')
for x,y in [(-6220,4560),*s[:2]]:
 print(x,y,[int(np.hypot(x-i,y-j)+max(0,abs(i+6200)-1800)*.4) for i,j in s])
for radius in [450,550,650]:
 g=v[v.site>=0].copy()
 g=g[[np.hypot(r.x-s[r.site][0],r.y-s[r.site][1])<radius for r in g.itertuples()]]
 p=a.merge(g.groupby(['site','n']).sec.mean().rename('ref'),on=['site','n'])
 print('Radius',radius,len(p),p.sec.mean(),p.ref.mean())
a['early']=a.start<1020
v['early']=v.start<1020
p=a.merge(v[v.site>=0].groupby(['site','n','early']).sec.mean().rename('ref'),on=['site','n','early'])
print('Time matched',len(p),p.sec.mean(),p.ref.mean(),p.sec.sum()-p.ref.sum())
