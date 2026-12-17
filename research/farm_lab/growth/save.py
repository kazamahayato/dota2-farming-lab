import json
from pathlib import Path
b=Path(__file__).resolve().parent
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
pri=read(b.parent/'duo/prior.json')
for f in sorted(b.glob('session*.json')):
 s=read(f)
 for team,r in s['teams'].items():
  assert r['cash']+r['spent']-r['passive']-309==r['earned']
  assert sum(n for g,n in r['route'])==20
  assert sum(g for g,n in r['route'])==r['earned']-(20*r['miss'] if team=='2' else 0)
  for old,(g,n) in zip(pri[team],r['route']):
   old[0]+=g
   old[1]+=n
print(pri)
(b/'prior.json').write_text(json.dumps(pri))

