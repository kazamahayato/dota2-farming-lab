"""Read replay headers, partition server updates, and keep source clocks intact."""
from reader import ROOT,HERE,CACHE
import gzip, bz2, io, json, hashlib, sys, collections, zstandard
import pandas as pd
import numpy as np
import polars as pl
def save(rows,name):
 pd.DataFrame(rows).to_csv(HERE/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.4f')
def header(path):
 with path.open('rb') as fp:
  bz=fp.read(3)==b'BZh';fp.seek(0)
  with (bz2.BZ2File(fp) if bz else zstandard.ZstdDecompressor().stream_reader(fp)) as f:buf=f.read(4096)
 assert buf[:8]==b'PBDEMS2\0'
 b=io.BytesIO(buf[16:])
 def v():
  n=0
  for shift in range(0,70,7):
   k=b.read(1)[0];n|=(k&127)<<shift
   if k<128:return n
  raise ValueError
 assert v()==1
 v();size=v();end=b.tell()+size;d={}
 while b.tell()<end:
  field,wire=divmod(v(),8)
  if wire==0:d[field]=v()
  elif wire==2:d[field]=b.read(v()).decode('utf8','replace')
  else:raise ValueError(wire)
 assert b.tell()==end
 return dict(build=d[13],directory=d[6].split('/')[-2],protocol=d[2],map=d.get(5),start_tick=d.get(15))
cols={
'E':'pid reliable unreliable nw xp earned passive spent lane neutral lh deny death_loss buyback',
'H':'handle pid x y hp maxhp mana maxmana base_ms range dmg_min dmg_max bonus level str agi int xp side armor last_attack bat regen mana_regen',
'C':'handle pid x y hp base_ms',
'I':'container slot handle item',
'U':'handle kind name team x y maxhp base_ms range dmg_min dmg_max bonus bat gold_min gold_max xp extra_xp armor regen',
'P':'handle x y hp maxhp last_attack tower_target life',
'D':'handle kind'}
def store(m):
 dest=CACHE/str(m);dest.mkdir(exist_ok=True)
 if (dest/'ok').exists():return
 data={k:io.BytesIO() for k in cols}
 with gzip.open(CACHE/f'{m}.gz') as f:
  for l in f:
   k=chr(l[0])
   if k in data:data[k].write(l[2:])
   else:assert k=='Z',l[:30]
 for k,buf in data.items():
  names=('tick t '+cols[k]).split()
  buf.seek(0)
  df=pl.read_csv(buf,separator=' ',has_header=False,new_columns=names,null_values=['-9999'],infer_schema_length=10000)
  assert len(df.columns)==len(names)
  df.write_parquet(dest/(k+'.parquet'))
 (dest/'ok').write_text('1')
def read(m,k):
 return pd.read_parquet(CACHE/str(m)/(k+'.parquet'))
def game(m):
 return json.loads((ROOT/f'local/games/{m}.json').read_bytes())
def manifest():
 rows=[];groups={}
 for r in pd.read_csv(HERE/'coverage.csv').itertuples():
  m=r.match;g=game(m)
  who=g['players'][r.slot]['steamAccountId']
  ok=who not in (0,4294967295,None)
  gkey=str(who) if ok else 'unknown'+str(m)
  ix=groups.setdefault(gkey,len(groups))
  rows.append(dict(match=m,hero=r.hero,group=r.group,slot=r.slot,utc=r.start_utc,parser=r.version,player_cluster=ix if ok else None,fold=int(hashlib.sha256(gkey.encode()).hexdigest(),16)%5,**header(ROOT/f'local/games/{m}.raw')))
 save(rows,'manifest')
 return pd.DataFrame(rows)
if __name__=='__main__':
 df=manifest()
 print(df.groupby(['directory','build','protocol']).size(),df.player_cluster.nunique(),df.fold.value_counts(),flush=True)
 for m in df.match:
  if (CACHE/f'{m}.gz').exists():store(m)
 print('partitions',len(list(CACHE.glob('*/ok'))))
