from pathlib import Path
import json,pandas as pd
a=json.loads(Path('all.json').read_text(encoding='utf8'))
r=next(r for r in a if r['rank']=='职业')
p=Path('../../local/same_wave')/r['match']
h=pd.read_parquet(p/'H.parquet').set_index('f');u=pd.read_parquet(p/'U.parquet')
f=24285
b=u[(u.f==f)&(u.kind<3)]
assert set(b.handle)==set(v['handle'] for v in r['units']) and (b.hp==b.mx).all()
trail=h.loc[f:int(round((r['t']+r['sec'])*30))]
r.update(sec=trail.t.iloc[-1]-h.loc[f].t,move=trail[['x','y']].diff().pow(2).sum(axis=1).pow(.5).sum(),t=h.loc[f].t,f=f,hero=h.loc[f].to_dict(),units=b.to_dict('records'))
r['attr']['xp']=5684
Path('pro.json').write_text(json.dumps(r,ensure_ascii=False),encoding='utf8')

