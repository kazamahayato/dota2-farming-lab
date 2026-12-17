from entry import *
from scipy.optimize import linear_sum_assignment
import statsmodels.formula.api as sm
a=pd.read_csv(F/'tracked.csv')
a['band']=pd.cut(a.near,[20,40,60],labels=['20-40','40-60'])
b=a[a.live12==1].copy()
for sec in (10,15,20,25,30):
 b['reach'+str(sec)]=b[['dist'+str(j) for j in range(1,sec+1)]].min(axis=1)<=6
b['end30']=b.jtime.where(b.jtime<=30)
x=b[b.group.isin(['冠绝','传奇'])]
def count(q):
 return q.groupby(['group','band'],observed=True).agg(n=('sec','size'),games=('match','nunique'),start=('live12','sum'),same_pack=('recover','sum'),rate=('recover','mean'),pre=('pre_all','mean'),post=('post_all','mean'),lane=('post_lane','mean'),wild=('post_j','mean')).reset_index()
export(count(a),'opportunities')
export(count(b),'started')
export(b.groupby(['group','band'],observed=True)[['near','dist','delay','end30','n0','n10','n15','n20','n25','n30','dist10','dist15','dist20','dist25']].median().reset_index(),'positions')
export(b.groupby(['group','band'],observed=True)[['reach10','reach15','reach20','reach25','reach30','recover']].mean().reset_index(),'reached')
print(x.groupby(['group','band'],observed=True)[['reach10','reach15','reach20','reach25','reach30','recover','end30']].mean().round(3))
results=[]
for name,q in [('20-40',x[x.near<=40]),('40-60',x[x.near>40]),('20-60',x),('20-40_all',a[a.group.isin(['冠绝','传奇'])&(a.near<=40)])]:
 h=q[q.high==1];l=q[q.high==0]
 cost=abs(h.near.values[:,None]-l.near.values)
 gap=abs(h.dist.values[:,None]-l.dist.values)
 bad=(h.hero.values[:,None]!=l.hero.values)|(cost>5)|(gap>5)
 ii,jj=linear_sum_assignment(cost+gap+10000*bad);mask=~bad[ii,jj]
 m=h.iloc[ii[mask]];n=l.iloc[jj[mask]]
 fit=sm.wls('recover ~ high+hero+side+minute+nw+near+dist+prior5+flow+mate16+opp16',q,weights=1/q.groupby('match').sec.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':q.match},use_t=True)
 res=dict(band=name,n=len(q),matches=q.match.nunique(),pairs=len(m),hi=m.recover.sum(),lo=n.recover.sum(),diff=fit.params.high,low=fit.conf_int().loc['high',0],upper=fit.conf_int().loc['high',1])
 results.append(res)
 print(name,res)
 if name=='20-40':
  print(q.groupby(['group','hero']).recover.agg(['sum','size']))
  print(q[~q.match.isin([9143741984,9143779297])].groupby('group').recover.agg(['size','sum']))
  print(np.percentile([l[l.match!=k].recover.mean()-h[h.match!=k].recover.mean() for k in q.match.unique()],[0,100]))
export(pd.DataFrame(results),'sensitivity')
