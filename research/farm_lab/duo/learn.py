from pathlib import Path
import csv,json
b=Path(__file__).resolve().parent
stats={2:[[0,0] for i in range(3)],3:[[0,0] for i in range(3)]}
for f in sorted(b.glob('session*.csv')):
 rows=[list(map(int,x)) for x in csv.reader(f.read_text(encoding='utf-8-sig').splitlines()) if x]
 assert len(rows)==20
 for team in (2,3):
  log=[r for r in rows if r[1]==team]
  assert [r[0] for r in log]==list(range(1,11))
  for block,tid,j,g,l,n,m,t,i in log:
   stats[team][j-1][0]+=g-(20*m+50*t+6*i if team==2 else 0)
   stats[team][j-1][1]+=1
  print(f.name,team,[sum(v) for v in list(zip(*log))[3:]])
print(stats)
if any(z[1] for z in stats[2]):
 (b/'prior.json').write_text(json.dumps(stats))

