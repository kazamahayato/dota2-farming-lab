"""Paired held-out trials and the exact spawn settings for diagnosis."""
import pandas as pd,json
from pathlib import Path
b=Path(__file__).resolve().parent
d=pd.read_csv(b/'waves.csv')
p=json.loads((b/'result.json').read_text())
a=d.query('phase=="base"').set_index('seed')
c=d.query('phase=="test"').set_index('seed')
table=a[['lh','gold']].join(c[['lh','gold']],lsuffix='_base',rsuffix='_new')
table['delta']=table.gold_new-table.gold_base
for seed in table.index:
 table.loc[seed,'hero_x']=-6300+(145 if seed%2==0 else -145)
 table.loc[seed,'hero_y']=3650+seed%3*27
 life=[120+seed*47%169,185+seed*31%171,235+seed*19%203]
 for i in range(3):table.loc[seed,'melee'+str(i+1)]=life[(i+seed)%3]
 table.loc[seed,'ranged']=110+seed*39%179
table=table.astype('int64')
assert table.delta.sum()==p['gain']
table.to_csv(b/'pairs.csv')
print(table[['lh_base','lh_new','gold_base','gold_new','delta']])
print('delta removing one pair',p['gain']-table.delta.max(),p['gain']-table.delta.min())
print(d.groupby('phase')[['gold','lh']].mean())

