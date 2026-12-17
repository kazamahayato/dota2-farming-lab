from pathlib import Path
import pandas as pd,json,numpy as np
out=[]
for r in json.loads(Path('all.json').read_text(encoding='utf8')):
 if r['near']<1500 or r['tower']<850:continue
 root=Path('../../local/same_wave')/r['match']
 h=pd.read_parquet(root/'H.parquet')
 h=h[h.t.between(r['t']-.001,r['t']+r['sec']+.001)]
 jump=h[np.hypot(h.x.diff(),h.y.diff())>100]
 u=pd.read_parquet(root/'U.parquet')
 u=u[u.handle.isin([v['handle'] for v in r['units'] if v['kind']==1])&(u.hp==0)]
 death=h[h.f.isin(u.groupby('handle').f.min())]
 out.append(dict(match=r['match'],rank=r['rank'],t=r['t'],death=death.t.tolist(),jump=jump[['t','x','y']].values.tolist(),lh=r['lh'],end=r['end']))
Path('timing.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(out[0])
