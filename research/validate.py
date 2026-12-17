import os
os.environ['OMP_NUM_THREADS']='1'
from checks import *
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import adjusted_rand_score
def validate():
 a=pd.read_csv(O/'mid_checks.csv')
 results=[]
 for r in M.itertuples():
  t=[];s=r.slot
  for line in Path(f'local/deaths/{r.match}.txt').read_text().splitlines():
   z=line.split()
   if z[0]=='K' and int(z[2])==s and ('goodguys' in z[3])==(s>=5) and 600<=float(z[1])<1200:t.append(float(z[1]))
  dt=np.diff(np.unique(t))
  results.append([r.match,len(t),len(dt),np.quantile(dt,.25),np.mean(dt<=1),np.mean(dt<=.8),np.mean(dt<=1.2),np.sum(dt==0)])
 v=a.merge(pd.DataFrame(results,columns=['match','kills','intervals','kill25','pct1','pct08','pct12','tied']))
 save(v,'validated')
 print(v.groupby('group')[['kills','kill25','pct1','pct08','pct12']].median().loc[G])
 print(v.pivot_table(index='hero',columns='group',values='pct1',aggfunc='median')[G])
 for b in [v,v[v['rank']<4]]:
  print('raw, adjusted, single',rho(b,'pct1'),rho(b,'pct1',['kills','income10']),[round(rho(b[b.hero==h],'pct1'),2) for h in v.hero.unique()])
 print('features',len(pd.read_csv(O/'scan.csv'))/6)
def cluster():
 c=pd.read_csv(O/'clips.csv').dropna().copy()
 fields=['steps','delta','extent','near','foe','depth']
 summaries=[];centers=[];stability=[]
 for mode,cols in [('space',fields),('combined',fields+['events','amount','neutral'])]:
  x=StandardScaler().fit_transform(c[cols])
  for k in [3,4,5,6]:
   labels=KMeans(k,n_init=15,random_state=4).fit_predict(x)
   c['cluster']=labels
   centers.append(c.groupby('cluster')[fields+['events','amount','neutral']].median().reset_index().assign(k=k,mode=mode))
   shares=pd.crosstab(c.match,c.cluster,normalize='index').reset_index().merge(M[['match','group','hero']]);shares['rank']=shares.group.map(G.index)
   for m in range(k):
    summaries.append([mode,k,m,rho(shares,m),rho(shares[shares['rank']<4],m),*shares.groupby('group')[m].median().loc[G]])
   if k==4:
    save(c,'windows_'+mode)
    stability.append([mode,np.mean([adjusted_rand_score(labels,KMeans(k,n_init=6,random_state=i).fit_predict(x)) for i in range(5)])])
 save(pd.concat(centers),'centers')
 b=pd.DataFrame(summaries,columns=['mode','k','cluster','rho','ladder',*G])
 save(b,'clusters')
 print(len(c),stability);print(b[b.k==4].round(2).to_string(index=False))
if __name__=='__main__':validate();cluster()
