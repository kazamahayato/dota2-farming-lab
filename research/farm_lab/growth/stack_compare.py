from pathlib import Path
import pandas as pd,json
b=Path(__file__).resolve().parent
rows=[]
for name in ['two01_summary','horizon01','stack01']:
 z=json.loads((b/(name+'.json')).read_text(encoding='utf-8-sig'))
 assert z['lane_gold']+z['neutral_gold']==z['reward']
 assert (z.get('cash',z.get('end_cash'))+z['spent']-z['start_cash'])==round(z['gpm']*10)
 rows.append(dict(run=name,lane=z['lane'],wild=z['neutral'],laneGold=z['lane_gold'],wildGold=z['neutral_gold'],farmGPM=z['reward']/10,GPM=z['gpm'],other=round(z['gpm']*10)-z['reward']-z['passive']))
df=pd.DataFrame(rows)
print(df.to_string(index=False))
df.to_csv(b/'stack_compare.csv',index=False)
