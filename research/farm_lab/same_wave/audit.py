import json,pandas as pd,numpy as np
from pathlib import Path
a=pd.read_csv('human_hits.csv',dtype={'match':str})
timing=json.loads(Path('timing.json').read_text(encoding='utf8'))
out=[]
for team in [2,3]:
 cases=json.loads(Path(f'commands{team}.json').read_text())
 file=Path(f'control{team}.txt')
 for i,c in enumerate(cases):
  m=c['m'];t=c['t']
  d=next(v for v in timing if v['match']==m and abs(v['t']-t)<.001)
  h=a[(a.match==m)&(abs(a.start-t)<.001)&(a.inf!='item_bfury')]
  assert len(d['death'])==4 and d['lh']==4
  f=h.rel.min();k=min(d['death'])-t
  print(m,t,len(h),f,round(k,2),round(c['sec'],2),len(c['cmd']))
  if not file.exists():continue
  runs=np.loadtxt(file,ndmin=2,encoding='utf-8-sig')
  assert len(runs)==3*len(cases)
  for n,lh,dead,end,hits,first,kill,clear,off,skip in runs[i::len(cases)]:
   assert (n-1)%len(cases)==i and 0<=lh<=dead<=4 and lh<=end<=4
   out.append(dict(match=m,start=t,team=team,trial=int(n),human_lh=d['lh'],lh=lh,dead=dead,end_lh=end,human_hits=len(h),hits=hits,human_first=f,first=first,first_abs=abs(first-f) if first>=0 else np.nan,human_death=k,death=kill,death_abs=abs(kill-k) if kill>=0 else np.nan,human_sec=c['sec'],clear=clear if clear>=0 else np.nan,offset=off,skips=skip))
if out:
 z=pd.DataFrame(out)
 z.to_csv('control.csv',index=False,float_format='%.3f')
 print(z.groupby(['match','start'])[['lh','dead','hits','first_abs','death_abs','offset','skips']].mean().round(2).to_string())
 print(z[['lh','dead','end_lh','skips']].sum())
 print(z[['first_abs','death_abs','offset','hits','human_hits']].median())
 print('full',sum(z.lh==4),'cleared',sum(z.dead==4),'first within 0.2',sum(z.first_abs<=.2),'death within 0.2',sum(z.death_abs<=.2))
