from pathlib import Path
import pandas as pd
import json
out=Path(__file__).resolve().parent/'oracle'
d=pd.read_csv(out/'live40.csv')
fit=d[d.run==1]
k=fit.actual.sum()/fit.pred.sum()
d['corrected']=k*d.pred
d['err']=(d.pred-d.actual).abs()
d['new_err']=(d.corrected-d.actual).abs()
d.to_csv(out/'live40_scored.csv',index=False,float_format='%.2f')
print(d.groupby('run').mean().round(2))
print('factor',k)
print(d.mean().round(2))
if d.run.max()>1:
 test=d[d.run>1]
 ok=bool(test.new_err.mean()<test.err.mean())
 (out/'live40_scale.json').write_text(json.dumps(dict(horizon=40,after_bf=True,fit_run=1,scale=k,improved_on_test=ok),indent=2))
