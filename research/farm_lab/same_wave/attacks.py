import pandas as pd,json
from pathlib import Path
rows=[]
for r in json.loads(Path('all.json').read_text(encoding='utf8')):
 if r['near']<1500 or r['tower']<850 or r['jump']>=100 or r['match']=='9147167777':continue
 t=r['t']
 a=pd.read_parquet(Path('../../local/same_wave')/r['match']/'A.parquet')
 a=a[a.t.between(t,t+r['sec']+.1)&a.name.str.contains('creep_goodguys' if r['side'] else 'creep_badguys')].copy()
 a['rel']=(a.t-t).round(3)
 a['match']=r['match'];a['start']=t
 print(r['match'],t,len(a),a.inf.unique(),a.rel.tolist(),a[a.left<=0].shape[0])
 rows.append(a)
pd.concat(rows).to_csv('human_hits.csv',index=False)
