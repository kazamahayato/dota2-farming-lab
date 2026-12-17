from paired_scan import *
import numpy as np,io,ast
cache=base/'longscan'
spec=Path('../storage.py').read_text(encoding='utf-8-sig').split('cols=')[1].split('def store')[0]
cols={k:'tick t '+v for k,v in ast.literal_eval(spec).items()}
cols.update(Q='t x y foe ally count',K='t name x y dmg hp inf',B='t',V='t')
def data(m,full=False):
 import polars as pl
 path=cache/(m+('.full' if full else '.lite'))
 dest=cache/(path.name+'data')
 if not (dest/'ok').exists():
  dest.mkdir(exist_ok=True)
  buffers={k:io.BytesIO() for k in cols}
  for l in path.open('rb'):
   if l[1:2]==b' ' and chr(l[0]) in cols:buffers[chr(l[0])].write(l[2:])
  for k,buf in buffers.items():
   buf.seek(0)
   if buf.getbuffer().nbytes:
    pl.read_csv(buf,separator=' ',has_header=False,new_columns=cols[k].split(),null_values=['-9999'],infer_schema_length=10000).write_parquet(dest/(k+'.parquet'))
  (dest/'ok').touch()
 return {k:pd.read_parquet(dest/(k+'.parquet')).sort_values('t',kind='stable') if (dest/(k+'.parquet')).exists() else pd.DataFrame(columns=v.split()) for k,v in cols.items() if not full or k not in 'PUD'}
def towers(a):
 ids=a['U'][a['U'].name.str.endswith('tower1_top')].handle.unique()
 assert len(ids)==2
 return [a['P'][(a['P'].handle==i)&(a['P'].hp<=0)].t.min() for i in ids]
def scan(m):
 a=data(m);ts=towers(a)
 if any(pd.isna(ts)):return
 q=a['Q'];h=a['H'];i=a['I']
 bf=i[(i.container=='H')&(i.slot<6)&(i['item']=='item_bfury')].t.min()
 valid=(q.t>max(ts))&(q.t>bf)&(q.t<1920)&(q['count']==9)&(np.interp(q.t,h.t,h.hp)>0)
 v=a['V'].t.values
 if len(v):valid&=np.searchsorted(v,q.t+1)==np.searchsorted(v,q.t-1)
 for _,g in q[valid].groupby((~valid).cumsum()[valid]):
  l,r=g.t.min(),g.t.max()
  if r-l<180:continue
  print(m,d.loc[d.match==int(m),'rank'].iloc[0],round(max(ts)),round(l,1),round(r,1),int(r-l),'enemy<1500',round((g.foe<1500).sum()/15),'ally',round((g.ally<1500).sum()/15),'home%',round((g.y+.25385*(g.x+5805)>=3946).mean()*100))
if __name__=='__main__':
 for path in sorted(cache.glob('*.lite')):scan(path.stem)
