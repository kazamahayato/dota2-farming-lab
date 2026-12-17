import numpy as np,pandas as pd
from scipy.spatial import cKDTree
from pathlib import Path
b=Path(__file__).resolve().parent
root=b.parents[1]
f=pd.read_csv(root/'pilot/entry/roads.csv')
road=f[f.lane=='top'][['x','y','arc']].to_numpy()
road[:,:2]-=128
road*=128
tr=cKDTree(road[:,:2])
np.savetxt(b/'road_top.csv',road,fmt='%.1f',delimiter=',')
rows=[]
for fn in (root/'local/lanehp').glob('*.npz'):
 with np.load(fn) as z:
  data=z['units'];edges=np.r_[0,z['edges'],len(data)]
 a=data[(data[:,1]==0)&(data[:,5]>0)]
 ix=np.searchsorted(edges[1:],np.flatnonzero((data[:,1]==0)&(data[:,5]>0)),side='right')
 xy=(a[:,3:5]-128)*128
 arc=road[tr.query(xy)[1],2]
 front=[]
 for t in range(599, min(1245,len(edges)-1)):
  i=np.where(ix==t)[0]
  l=i[a[i,2]==0];r=i[a[i,2]==1]
  if not len(l) or not len(r):front.append(None);continue
  x=l[arc[l].argmax()];y=r[arc[r].argmin()]
  front.append((arc[x],arc[y],(xy[x]+xy[y])/2,a[x,0],a[y,0],set(a[i,0])))
 for j in range(1,min(601,len(front)-30)):
  u,v=front[j-1:j+1]
  if not u or not v or v[1]-v[0]<1600 or u[1]-u[0]>800:continue
  if u[3] in v[5] and u[4] in v[5]:continue
  mid=(v[0]+v[1])/2
  pred=road[abs(road[:,2]-mid).argmin(),:2]
  dt=(v[1]-v[0]-500)/650
  for k in range(1,31):
   w=front[j+k]
   if w and -400<w[1]-w[0]<=500:
    rows.append([fn.stem,j+599,k,dt,*pred,*w[2],np.linalg.norm(pred-w[2]),abs(k-dt),v[3] in w[5] and v[4] in w[5]])
    break
d=pd.DataFrame(rows,columns='match t actual_dt pred_dt px py x y err terr alive'.split())
d.to_csv(b/'forecast.csv',index=False)
print(road.shape,road[-1])
for a in [d,d[d.alive],d[~d.alive]]:
 print(len(a),a.match.nunique(),a[['err','terr','actual_dt']].quantile([.5,.9]).round(1), (a.err<300).mean())
