from pathlib import Path
import pandas as pd
o=Path(__file__).resolve().parent/'oracle'
a=pd.read_csv(o/'expiry_runs.csv',encoding='utf-8-sig')
assert a.run.is_unique and (a.total==a.lane+a.neutral).all()
assert (a.postL<=a.lane).all() and (a.postN<=a.neutral).all()
a['miss']=a[['miss_near','miss_mid','miss_far']].sum(axis=1)
assert (a.miss>=a.targetN).all()
a['conversion']=a.lh/(a.lh+a.miss)
a['post']=(a.postL+a.postN)/6
ref=pd.read_csv(o/'legs_runs.csv').query('cap==1100').iloc[0]
a['delta']=a.total-ref.total10to20
a['post_delta']=a.post-(ref.lane14to20+ref.neutral14to20)/6
a.to_csv(o/'expiry_detail.csv',index=False,encoding='utf-8-sig')
print(a[['run','version','bf','total','lane','neutral','post','conversion','delta','post_delta']].round(2).to_string(index=False))
r=a.groupby('version').agg(n=('run','size'),total=('total','mean'),lane=('lane','mean'),neutral=('neutral','mean'),postL=('postL','mean'),postN=('postN','mean'),post=('post','mean'),delta=('delta','mean'),low=('total','min'),high=('total','max'),lh=('lh','sum'),miss=('miss','sum'),targetN=('targetN','sum'))
r['conversion']=r.lh/(r.lh+r.miss)
r.to_csv(o/'expiry_summary.csv',encoding='utf-8-sig')
print(r.round(3).to_string())

