from paired_scan import *
import numpy as np
for m,r,b,ts,raw,slot in games():
 if not b:continue
 a=json.loads(raw.with_suffix('.state' if raw.parent.name!='games' else '.json').read_bytes())
 if 'damageSeconds' not in a:continue
 seq=a['positionTrack'];v={x['t'] for x in a['damageSeconds'] if (x['a']==slot or x['v']==slot) and min(x['a'],x['v'])>=0}
 p=np.array([z['p'] for z in seq],float).reshape(-1,10,2)
 t=np.array([z['t'] for z in seq]);h=p[:,slot];p[:,slot]=p[:,slot].copy()
 dist=np.linalg.norm(p-h[:,None],axis=2)*128;dist[:,slot]=99999
 half=(h[:,1]-128)*128+.25385*((h[:,0]-128)*128+5805)>=3946
 free=(t>max(ts))&(t<1850)&(~np.isin(t,list(v)))&(h[:,0]>0)
 for win in [180]:
  ii=np.flatnonzero(np.convolve(free.astype(int),np.ones(win),mode='valid')==win)
  if len(ii):
   best=max(((half[i:i+win].sum(),(dist[i:i+win,:5].min(1)>1500).sum(),(dist[i:i+win].min(1)>1500).sum(),i) for i in ii),key=lambda x:sum(x[:3]))
   print(m,r,round(max(ts)),len(seq),tuple(map(int,best)),t[ii[0]],t[ii[-1]])
