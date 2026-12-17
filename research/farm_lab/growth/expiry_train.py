from pathlib import Path
import pandas as pd, numpy as np
o=Path(__file__).resolve().parent/'oracle'
a=pd.read_csv(o/'expiry_replay.csv')
a=a[a.hp<=600].copy()
a['cell']=np.searchsorted([100,200,300,400,500],a.hp)*5+np.searchsorted([10,25,50,85],a.dps)
train=a.split.eq('train')
curves=np.ones((30,26))
rows=[]
for t in range(1,26):
 ok=a.ttl.notna()|(a.follow>=t)
 y=(a.ttl.fillna(np.inf)>t).astype(float)
 tr=train&ok
 global_mean=y[tr].mean()
 groups=y[tr].groupby(a.cell[tr]).agg(['size','sum']).reindex(range(30),fill_value=0)
 estimate=(groups['sum']+20*global_mean)/(groups['size']+20)
 curves[:,t]=np.minimum(curves[:,t-1],estimate.to_numpy())
 pred=curves[a.cell,t]
 hp_rate=y[tr].groupby(a.cell[tr]//5).mean()
 hp_pred=(a.cell//5).map(hp_rate)
 if t in [3,6,10,15]:
  for split in ['val','test','external']:
   valid=ok&a.split.eq(split)
   e=pd.DataFrame({'match':a.match[valid],'flat':(y[valid]-global_mean)**2,'model':(y[valid]-pred[valid])**2,'hp_only':(y[valid]-hp_pred[valid])**2})
   means=e.groupby('match').mean().mean()
   rows.append([split,t,len(e),means.flat,means.model,1-means.model/means.flat,means.hp_only,1-means.model/means.hp_only])
r=pd.DataFrame(rows,columns=['split','seconds','n','flat','model','reduction','hp_only','dps_improvement'])
r.to_csv(o/'expiry_validation.csv',index=False)
print(r.round(3).to_string(index=False))
(o/'expiry_table.lua').write_text('local survival={\n'+',\n'.join('{'+','.join(f'{v:.4f}' for v in row)+'}' for row in curves)+'\n}\n')


