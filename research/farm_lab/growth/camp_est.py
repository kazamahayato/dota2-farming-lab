from pathlib import Path
import pandas as pd
b=Path(__file__).resolve().parent
a=[]
for f in (b.parents[1]/'local/waves').glob('*.txt'):
 for r in f.read_text().splitlines():
  if not r.startswith('W '):continue
  _,t,owner,w,x,y,_,_,g,name=r.split()
  if 600<=float(t)<1200 and int(g)>0:
   a.append([f.stem,float(t),owner,round(float(w)),(int(x)-128)*128,(int(y)-128)*128,int(g),name])
d=pd.DataFrame(a,columns='match t owner birth x y gold name'.split())
d=d.sort_values('t')
d['run']=d.groupby(['match','x','y','owner']).t.transform(lambda x:x.diff().gt(6).cumsum())
c=d.groupby(['match','x','y','owner','run']).agg(gold=('gold','sum'),count=('gold','size'),duration=('t',lambda a:a.max()-a.min()),species=('name',lambda a:','.join(sorted(a)))).reset_index()
c=c[(c.duration<=20)&(c['count']>=2)]
s=c.groupby(['x','y']).agg(n=('gold','size'),avg=('gold','mean'),p10=('gold',lambda a:a.quantile(.1)),p90=('gold',lambda a:a.quantile(.9)),types=('species','nunique')).round(1).reset_index()
s.to_csv(b/'camp_est.csv',index=False)
print(s[(s.x+5805)*.25385+s.y-3946>0])
print(d[d.name.str.contains('mud_golem')].name.value_counts())


