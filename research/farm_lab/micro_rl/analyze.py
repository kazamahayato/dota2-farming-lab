"""Reconcile a completed local experiment and export its selected policy separately."""
import re,sys,math,json,itertools
from pathlib import Path
import pandas as pd
B=Path(__file__).resolve().parent
def read(log):
 data={}
 for line in log.splitlines():
  m=re.search(r'\bRL W (\d+ (?:train|test|base) [\d .-]+)',line)
  if not m:continue
  a=m[1].split()
  assert len(a)==16,a
  assert (a==data.setdefault(int(a[0]),a))
 d=pd.DataFrame([data[i] for i in sorted(data)],columns='wave phase arm seed lh gold wallet kills aimed attacks moves dead reason elapsed credited valid'.split())
 for k in d.columns.drop('phase'):d[k]=pd.to_numeric(d[k])
 assert (d.wave==d.index+1).all()
 print(d.groupby(['phase','arm']).agg({'wave':'size','lh':'sum','gold':'sum','attacks':'sum','aimed':'sum','dead':'sum'}))
 assert len(d)==56 and (d.valid==1).all() and (d.lh==d.kills).all() and (d.wallet==d.gold).all() and (d.gold==d.credited).all()
 return verify(d)
def verify(d):
 assert len(d)==56 and (d.wave==d.index+1).all()
 a=d[d.phase=='train']
 assert len(a)==32
 count=[0]*4;gold=[0]*4
 for r in a.itertuples():
  best=count.index(0) if 0 in count else max(range(4),key=lambda i:gold[i]/count[i]+145*math.sqrt(math.log(r.wave+1)/count[i]))
  assert r.arm==best+1 and r.seed==count[best]%8+1,(r.wave,best+1,r.arm)
  count[best]+=1;gold[best]+=r.gold
 w=1+max(range(4),key=lambda i:gold[i]/count[i])
 b=d[d.phase=='base'].set_index('seed').sort_index()
 t=d[d.phase=='test'].set_index('seed').sort_index()
 assert list(b.index)==list(t.index)==list(range(9,21)) and set(t.arm)=={w} and set(b.arm)=={1}
 diff=t.gold-b.gold
 p=sum(abs(sum(diff.values*sign))>=abs(sum(diff)) for sign in itertools.product([-1,1],repeat=len(diff)))/2**len(diff)
 result=dict(selected=w,train_count=count,train_reward=gold,base_lh=int(b.lh.sum()),test_lh=int(t.lh.sum()),base_gold=int(b.gold.sum()),test_gold=int(t.gold.sum()),gain=int(diff.sum()),pairs_won=int((diff>0).sum()),pairs_lost=int((diff<0).sum()),pairs_tied=int((diff==0).sum()),paired_sign_flip_p=p)
 print(result)
 return d,result
if __name__=='__main__':
 path=Path(sys.argv[1]);d,result=read(path.read_text(encoding='utf8',errors='replace'))
 d.to_csv(B/'waves.csv',index=False)
 (B/'result.json').write_text(json.dumps(result,indent=2))

