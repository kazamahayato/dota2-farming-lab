from paired_scan import *
import numpy as np, io
cache=base/'pairscan'
def read(m):
 import polars as pl
 import ast
 spec=Path('../storage.py').read_text(encoding='utf-8-sig').split('cols=')[1].split('def store')[0]
 cols={k:'tick t '+v for k,v in ast.literal_eval(spec).items()}
 cols.update(Q='t x y foe ally count',K='t name x y dmg hp inf',B='t',V='t')
 path=cache/(m+'-data')
 path.mkdir(exist_ok=True)
 if not (path/'ok').exists():
  data={k:io.BytesIO() for k in cols}
  for l in (cache/m).open('rb'):
   if chr(l[0]) in data:data[chr(l[0])].write(l[2:])
  for k,buf in data.items():
   buf.seek(0)
   if buf.getbuffer().nbytes:
    pl.read_csv(buf,separator=' ',has_header=False,new_columns=cols[k].split(),null_values=['-9999'],infer_schema_length=10000).write_parquet(path/(k+'.parquet'))
  (path/'ok').touch()
 return {k:pd.read_parquet(path/(k+'.parquet')).sort_values('t',kind='stable') if (path/(k+'.parquet')).exists() else pd.DataFrame(columns=v.split()) for k,v in cols.items() if k not in 'PUD'}
def ranges(a,radius):
 m,rank,_,ts,_,_=a
 data=read(m)
 q=data['Q'].copy()
 h=data['H']
 inv=data['I']
 bf=inv[(inv.container=='H')&(inv.slot<6)&(inv['item']=='item_bfury')].t.min()
 q['inhalf']=q.y+.25385*(q.x+5805)>=3946
 valid=(q.t>=max(ts))&(q.t>=bf)&(q.t<=1200)&(q['count']==9)&(q.foe>=radius)&(q.ally>=radius)&q.inhalf
 for t in data['V'].t: valid&=abs(q.t-t)>2
 for _,g in q[valid].groupby((~valid).cumsum()[valid]):
  l,r=g.t.min(),g.t.max()
  if r-l>=9:
   print(m,rank,round(bf),round(l,1),round(r,1),round(r-l),list(map(int,g.iloc[0][['x','y']])),list(map(int,g.iloc[-1][['x','y']])))
if __name__=='__main__':
 import sys
 for a in games():
  if (cache/a[0]).exists(): ranges(a,int(sys.argv[1]))
