import pandas as pd,numpy as np
from pathlib import Path
b=Path(__file__).resolve().parent
a=pd.read_csv(b/'windows20.csv')
assert a.match.nunique()==81
q=a[a.quiet & (a.dur==60)]
s=a[(a.dur==600)]
print(s[['level10','nw10','bf','passive']].median())
print(s.clean.sum(),s.quiet.sum(),s.solo.sum())
print(a[(a.dur==600)&(a.pvp==0)].shape)
print('pre post', 1036*60/140.9+88,3840*60/459.1+88)
data=[]
for k,v in [('quiet',q),('solo',q[q.solo]),('start',q[q.nw10.between(4019,5019)]),('level7',q[q.level10==7]),('pre',q[q.share==0]),('post',q[q.share==1]),('post15',q[(q.share==1)&(q.t>=900)]),('30',a[a.quiet&(a.dur==30)]),('120',a[a.quiet&(a.dur==120)]),('10min',s)]:
 print(k,len(v),v.match.nunique(),v.t.nunique())
 for col in ['gpm','farm']:
  g=v.groupby('match')[col].mean()
  agg=[v[col].mean(),v[col].median(),g.mean(),g.median(),v.groupby('t')[col].mean().mean()]
  print(col,np.round(agg,1))
  data.append([k,col,len(v),v.match.nunique(),*agg])
pd.DataFrame(data,columns='group metric windows games mean median equalgame equalgameMedian equalminute'.split()).to_csv(b/'summary20.csv',index=False,float_format='%.2f')
print(q.groupby('t').gpm.agg(['size','mean']))
