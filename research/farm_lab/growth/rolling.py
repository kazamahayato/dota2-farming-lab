from pathlib import Path
import numpy as np,pandas as pd
from scipy.spatial import cKDTree
b=Path(__file__).resolve().parent
road=np.loadtxt(b/'road_top.csv',delimiter=',')
tr=cKDTree(road[:,:2])
d=pd.read_csv(b/'forecast.csv')
out=[]
for m,w in d.groupby('match'):
 with np.load(b.parents[1]/'local/lanehp'/f'{m}.npz') as z:
  data=z['units'];edges=np.r_[0,z['edges'],len(data)]
 mask=(data[:,1]==0)&(data[:,5]>0)
 a=data[mask];ix=np.searchsorted(edges[1:],np.flatnonzero(mask),side='right')
 xy=(a[:,3:5]-128)*128
 arc=road[tr.query(xy)[1],2]
 for r in w.itertuples():
  for lead in [3,5,10]:
   if r.actual_dt<lead:continue
   t=r.t+r.actual_dt-lead
   i=np.where(ix==t)[0]
   l=i[a[i,2]==0];h=i[a[i,2]==1]
   if not len(l) or not len(h):continue
   x=arc[l].max();y=arc[h].min()
   pred=road[abs(road[:,2]-(x+y)/2).argmin(),:2]
   out.append([m,r.t,t,lead,r.err,np.linalg.norm(pred-[r.x,r.y]),abs(max(0,(y-x-500)/650)-lead)])
z=pd.DataFrame(out,columns='match start t lead initial err terr'.split())
z.to_csv(b/'rolling.csv',index=False)
print(z.groupby('lead').agg(n=('err','size'),initial=('initial','median'),med=('err','median'),p90=('err',lambda a:a.quantile(.90)),terr=('terr','median'),hit=('err',lambda a:(a<=300).mean())))
