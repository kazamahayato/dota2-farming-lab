from legs import q,meta,root,o
import pandas as pd
out=[]
for r in q.itertuples():
 mid=r.match
 own='badguys' if meta.loc[mid,'side']==1 else 'goodguys'
 c=[0,0,0,0]
 for line in (root/'benchPrice'/f'{mid}.txt').read_text().splitlines():
  if not line.startswith('K '):continue
  _,t,name,ill,kill,x,y,_,_=line.split()
  if ill=='true' or kill!='true' or own in name or not r.t<=float(t)<r.t+60:continue
  outside=float(y)+.25385*(float(x)+5805)<3946
  c[2*int('neutral_' in name)+int(outside)]+=1
 out.append([*c])
q[['li','lo','ni','no']]=out
q.to_csv(o/'legs_half.csv',index=False)
for g in (q[q.outside==0],q[(q.outside==0)&(q.lo==0)&(q.no==0)],q[(q.outside==0)&(q.lo==0)&(q.no==0)&q.close]):
 print('n',len(g),g.match.nunique(),g[['L','N','lane','neutral','income','li','lo','ni','no']].mean().round(1).to_dict())
 print(g.groupby(g.L>0)[['lane','neutral','income']].mean().round(1))
