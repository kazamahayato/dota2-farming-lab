import pandas as pd,numpy as np
from pathlib import Path
b=Path(__file__).resolve().parent
a=pd.read_csv(b/'windows20.csv')
a=a[a.dur==60].copy()
for m,d in a.groupby('match'):
 lines=(b.parents[1]/'local/bench20'/f'{m}.txt').read_text().splitlines()
 e=np.array([l.split()[1:] for l in lines if l.startswith('E ')],float)
 e=e[np.argsort(e[:,1],kind='stable')]
 l,n,k=np.diff(e[:,10:13],axis=0).T
 c=np.cumsum(np.vstack([np.zeros(4),np.array([k*((l>0)&(n==0)),k*((n>0)&(l==0)),k*((l>0)&(n>0)),k*((l==0)&(n==0))]).T]),axis=0)
 ix=lambda t: np.searchsorted(e[:,1],t+.001,side='right')-1
 a.loc[d.index,['L','N','both','other']]=c[ix(d.t+60)]-c[ix(d.t)]
assert (a.lh==a[['L','N','both','other']].sum(axis=1)).all()
a.to_csv(b/'kills20.csv',index=False)
q=a[a.quiet]
for name,d in [('all',a),('quiet',q),('pre',q[q.share==0]),('post',q[q.share==1]),('soloPost',q[q.solo&(q.share==1)]),('same',q[q.bf.between(680,800)&(q.share==1)])]:
 print(name,len(d),d.match.nunique(),d[['L','N','both','other','lh','lane','neutral','passive','gpm']].mean().round(3).to_dict())
print(q[['L','N','both','other']].sum())
