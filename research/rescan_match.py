from rescan_stats import *
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
y=pd.read_csv(O/'approach.csv').join(a.groupby('match').side.first(),on='match')
l=y[y.code==0].reset_index(drop=True);h=y[y.code==3].reset_index(drop=True)
ds=cdist(l[['px','py']],h[['px','py']])
def pair(same,radius):
 ok=(ds<=radius)&(l.hero.to_numpy()[:,None]==h.hero.to_numpy())&((l.side.to_numpy()[:,None]==h.side.to_numpy())|(~np.bool_(same)))
 i,j=linear_sum_assignment(np.where(ok,ds,10000));v=ok[i,j];i=i[v];j=j[v]
 cols=['match','hero','t','px','py','cx','cy','nearest','target','direct','gap','first_to_hit','hit_to_kill','before','pvp','side']
 r=pd.concat([l.iloc[i][cols].reset_index(drop=True).add_prefix('legend_'),h.iloc[j][cols].reset_index(drop=True).add_prefix('immortal_')],axis=1)
 r['separation']=ds[i,j]
 if same and radius==6:save(r,'matched')
 print(same,radius,len(r),r.legend_match.nunique(),r.immortal_match.nunique())
 for f in ['gap','direct','nearest','target','first_to_hit','before']:
  u=r['legend_'+f];v=r['immortal_'+f]
  print(f,round(u.median(),2),round(v.median(),2),round((v-u).median(),2),(v<u).sum(),end=' | ')
 print()
for same in [True,False]:
 for radius in [4,6,8,10]:pair(same,radius)
