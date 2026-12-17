from pathlib import Path
import numpy as np,pandas as pd
from scipy.spatial import cKDTree
b=Path(__file__).resolve().parent
road=np.loadtxt(b/'road_top.csv',delimiter=',')
tr=cKDTree(road[:,:2])
rows=[]
for fn in (b.parents[1]/'local/lanehp').glob('*.npz'):
 with np.load(fn) as z:
  data=z['units'];edges=np.r_[0,z['edges'],len(data)]
 mask=(data[:,1]==0)&(data[:,5]>0)
 a=data[mask];ix=np.searchsorted(edges[1:],np.flatnonzero(mask),side='right')
 xy=(a[:,3:5]-128)*128
 arc=road[tr.query(xy)[1],2]
 front=[]
 for t in range(599,min(1265,len(edges)-1)):
  i=np.where(ix==t)[0]
  l=i[a[i,2]==0];r=i[a[i,2]==1]
  x=l[arc[l].argmax()] if len(l) else None
  y=r[arc[r].argmin()] if len(r) else None
  front.append((x,y))
 for j in range(1,min(601,len(front)-60)):
  u,v=front[j-1:j+1]
  if v.count(None)!=1 or None in u:continue
  t=j+599
  lag=(30-t%30)*325
  L=-lag if v[0] is None else arc[v[0]]
  R=road[-1,2]+lag if v[1] is None else arc[v[1]]
  pred=road[abs(road[:,2]-(L+R)/2).argmin(),:2]
  dt=max(0,(R-L-500)/650)
  for k in range(1,61):
   x,y=front[j+k]
   if x is not None and y is not None and -400<arc[y]-arc[x]<=500:
    act=(xy[x]+xy[y])/2
    rows.append([fn.stem,t,k,dt,*pred,*act,np.linalg.norm(pred-act),abs(k-dt)])
    break
d=pd.DataFrame(rows,columns='match t actual_dt pred_dt px py x y err terr'.split())
d.to_csv(b/'forecast_missing.csv',index=False)
print(len(d),d.match.nunique(),d[['err','terr','actual_dt']].quantile([.5,.9]).round(1), (d.err<300).mean())
