import pandas as pd,numpy as np,json
from pathlib import Path
rows=[]
for team in [2,3]:
 path=Path(f'observed{team}.txt')
 if not path.exists():continue
 cases=[r for r in sorted(json.load(open('all.json',encoding='utf8')),key=lambda r:r['t']) if r['near']>=1500 and r['tower']>=850 and r['jump']<100 and r['side']==team-2 and r['match']!='9147167777']
 if team==3:cases.append(json.loads(Path('pro.json').read_text(encoding='utf8')))
 for line in path.read_text(encoding='utf-8-sig').splitlines():
  n,t,agi,dmg,lh,sec,move,x,y=map(float,line.split())
  r=cases[(int(n)-1)%len(cases)];h=r['hero'];px,py=r['end']
  rows.append(dict(rank=r['rank'],match=r['match'],team=team,n=int(n),start=r['t'],clock=t,level=r['attr']['level'],agi=agi,target_agi=h['agi'],damage=dmg,target_damage=h['bonus']+(h['lo']+h['hi'])/2,human_lh=r['lh'],ai_lh=lh,human_sec=r['sec'],ai_sec=sec,human_move=r['move'],ai_move=move,human_x=px,human_y=py,ai_x=x,ai_y=y,offset=np.hypot(x-px,y-py)))
a=pd.DataFrame(rows)
a['valid']=(abs(a.damage-a.target_damage)<1.1)&(abs(a.agi-a.target_agi)<.2)&(a.ai_sec>0)&(a['rank']=='冠绝')&(a.match!='9143741984')
a.to_csv('paired.csv',index=False,float_format='%.3f')
print(a.drop(columns='rank').groupby(['match','start']).mean()[['ai_lh','human_sec','ai_sec','human_move','ai_move','offset','valid']].round(2).to_string())
z=a[a.valid].drop(columns='rank').groupby(['match','start']).mean()
print(z.mean())



