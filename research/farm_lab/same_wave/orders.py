import pandas as pd,json
from pathlib import Path
def trace(r,show=False):
 m=r['match'];t=r['t'];o=pd.read_parquet('../../local/route_bc/'+m+'/O.parquet')
 a=o[o.t.between(t,t+r['sec'])].copy()
 b=o[(o.t<t)&o.order.isin([1,2,3,4,10,21])].tail(1)
 a=pd.concat([b,a]);a['dt']=(a.t-t).round(4)
 if show:
  print(m,t,r['sec'],a.order.value_counts().to_dict(),a.queued.sum(),a.controlled.unique(),[(v['id'],v['handle']) for v in r['units'] if v['kind']==1])
  print(a[['dt','order','wx','wy','target','ability']].head(4).to_string(index=False),a.target.unique())
 return a
if __name__=='__main__':
 for r in json.load(open('all.json',encoding='utf8')):
  if r['near']>=1500 and r['tower']>=850 and r['jump']<100 and r['match'] not in ['9147167777','9143741984']:trace(r,True)
