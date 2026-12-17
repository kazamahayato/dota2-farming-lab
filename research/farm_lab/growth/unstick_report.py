from pathlib import Path
import pandas as pd
o=Path(__file__).resolve().parent/'oracle'
a=pd.read_csv(o/'unstick_runs.csv')
assert a.run.is_unique and (a.total==a.lane+a.neutral).all()
assert (a.max_gap>=a.second_gap).all() and (a.second_gap>=a.third_gap).all()
h=pd.read_csv(o/'expiry_runs.csv').query("version=='hybrid'")
print(a.to_string(index=False))
print("Historical", h.total.mean(),h.total.median())
for k,g in a[a.control_fault==0].groupby('build'):
 print(k,len(g),g[['total','lane','neutral','max_gap','timeouts','clip']].mean().round(1).to_dict())
 print('avg change vs historical',round(g.total.mean()-h.total.mean(),1))
 print('avg change vs probe',round(g.total.mean()-a.total.iloc[0],1))

