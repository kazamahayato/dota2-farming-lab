from pathlib import Path
import pandas as pd,json
base=Path('../../local')
d=pd.read_csv('../route_bc/splits.csv')
slots={r.match:r.slot for f in ['../opponent/matches.csv',base/'route_bc/extra.csv'] for r in pd.read_csv(f).itertuples()}
def games():
 for a in d[d['rank'].isin(['冠绝','传奇'])].itertuples():
  m=str(a.match)
  raw=next((base/f/(m+'.raw') for f in ['games','opp','route_bc/extra'] if (base/f/(m+'.raw')).exists()),None)
  if not raw: continue
  file=raw.with_suffix('.state' if raw.parent.name!='games' else '.json')
  if not file.exists():continue
  data=json.loads(file.read_bytes())
  k={u['building'].replace('npc_dota_',''):u['time'] for u in data.get('buildingKills',[])}
  t=[k.get(s+'_tower1_'+('top' if a.side else 'bot'),9999) for s in ['goodguys','badguys']]
  yield m,a.rank,a.side,t,raw,slots[a.match]
if __name__=='__main__':
 for m,r,b,t,raw,slot in games():
  if max(t)<1450 or r=='传奇':print(m,r,b,*map(int,t),slot)
