from pathlib import Path
import numpy as np,pandas as pd,json
from scipy.stats import rankdata,entropy
from collections import Counter
P=Path('pilot');O=P/'discovery';O.mkdir(exist_ok=True)
M=pd.read_csv(P/'matches.csv')
G=['传奇','万古','超凡','冠绝','职业']
N=pd.read_csv(P/'links/nodes.csv');F=pd.read_csv(P/'farm.csv').query('target==1')
def save(x,n):x.to_csv(O/(n+'.csv'),index=False,float_format='%.6f',encoding='utf-8-sig')
def ent(x):return entropy(list(Counter(x).values()),base=2)
def ac(x,k):
 a=x[:-k];b=x[k:]
 return np.corrcoef(a,b)[0,1] if min(a.std(),b.std()) else 0
def make():
 data=[];clips=[];people={}
 for r in M.itertuples():
  k=r.match;s=r.slot
  m=json.load(open(f'local/games/{k}.json','rb'));n=m['durationSeconds']
  acc=m['players'][s]['steamAccountId'];pid=people.setdefault(acc,len(people))
  p=np.asarray([a['p'] for a in m['positionTrack'][:n]],float).reshape(n,10,2)
  p[p<0]=np.nan
  if s>=5:p=256-p
  xy=p[:,s];alive=np.isfinite(xy[:,0]);dist=np.linalg.norm(p-xy[:,None],axis=2);dist[:,s]=np.nan
  near=pd.DataFrame(dist[:,s//5*5:s//5*5+5]).min(axis=1).values
  foe=pd.DataFrame(dist[:,5-s//5*5:10-s//5*5]).min(axis=1).values
  move=np.r_[0,np.linalg.norm(np.diff(xy,axis=0),axis=1)]
  f=F[F.match==k];q=N[N.match==k];cash=np.zeros((n,2))
  np.add.at(cash,(f.t.astype(int),f.source-13),f.gold)
  for start,end,period in [(0,600,'early'),(600,1200,'mid'),(0,n,'full')]+[(a,a+30,'clip') for a in range(0,1200,30)]:
   sl=slice(start,end);u=q[(q.t>=start)&(q.t<end)];t=u.t.values
   dt=np.diff(t);v=np.diff(u[['Xnorm','Ynorm']].values,axis=0);l=np.linalg.norm(v,axis=1)
   c=cash[sl];A=alive[sl];x=xy[sl][A];a=near[sl];b=foe[sl]
   d=dict(match=k,person=pid,hero=r.hero,group=r.group,period=period,start=start)
   if period=='clip':
    if A.sum()<25:continue
    clips.append(dict(**d,amount=c.sum(),events=len(t),steps=np.nansum(move[start+1:end]),delta=np.linalg.norm(x[-1]-x[0]),extent=np.linalg.norm(np.ptp(x,axis=0)),near=np.nanmedian(a),foe=np.nanmedian(b),neutral=c[:,1].sum(),depth=np.mean(x.sum(axis=1))))
    continue
   mins=(end-start)/60;ang=np.arctan2(v[:,1],v[:,0]);turn=np.degrees(np.arccos(np.cos(np.diff(ang))))[(l[1:]>0)&(l[:-1]>0)]
   cells=(x//16).astype(int);cells=cells[:,0]*100+cells[:,1]
   freq=c.sum(1)>0;ix=t.astype(int)-start;dead=np.r_[0,(~A).cumsum()];no_dead=(dead[ix[1:]+1]==dead[ix[:-1]])
   d.update(rate=len(t)/mins,gpm=c.sum()/mins,lane=c[:,0].sum()/mins,jungle=c[:,1].sum()/mins,amount_per_node=c.sum()/len(t),alive_rate=A.mean(),alive_gpm=c[A].sum()*60/A.sum(),alive_nodes=A[ix].sum()*60/A.sum(),same=np.mean(l==0),line_pm=np.nansum(l)/mins,turn50=np.nanmedian(turn),area=len(set(cells)),spatial_entropy=ent(cells),transition_entropy=ent(zip(cells[:-1],cells[1:]))-ent(cells[:-1]),path_pm=np.nansum(move[start+1:end])/mins,stationary=np.nanmean(move[start+1:end]==0),depth=np.mean(x.sum(1)),teammate10=np.nanmean(a[A]<=10),enemy10=np.nanmean(b[A]<=10),switch=np.mean(np.diff(u.kind)!=0),ac30=ac(freq,30),ac60=ac(freq,60),lane30=ac(c[:,0]>0,30),jg60=ac(c[:,1]>0,60))
   for name,arr in [('gap',dt),('length',l),('mate',a),('foe',b),('live_gap',dt[no_dead]),('cash',u.gold)]:
    for pct in [25,50,75,90]:d[name+str(pct)]=np.nanpercentile(arr,pct)
   data.append(d)
 save(pd.DataFrame(data),'features');save(pd.DataFrame(clips),'clips')
def scan():
 z=pd.read_csv(O/'features.csv');stats=[];rng=np.random.default_rng(1228)
 for period in ['mid','early','full']:
  for top in [5,4]:
   a=z[(z.period==period)&z.group.isin(G[:top])].sort_values(['hero','group']);features=a.columns[6:]
   y=a.group.map(G.index).values.reshape(3,-1);y=(y-y.mean())/y.std()
   X=rankdata(a[features].values.reshape(3,-1,len(features)),axis=1)
   X=(X-X.mean(1,keepdims=True))/np.maximum(1e-8,X.std(1,keepdims=True))
   rho=(X*y[:,:,None]).mean(axis=1);obs=rho.mean(0)
   rand=y[np.arange(3)[None,:,None],rng.random((9999,*y.shape)).argsort(2)]
   null=rand.reshape(len(rand),-1)@X.reshape(y.size,-1)/y.size
   mx=np.abs(null).max(1)
   for i,col in enumerate(features):
    stats.append([period,top,col,obs[i],*rho[:,i],(1+(np.abs(null[:,i])>=abs(obs[i])-1e-9).sum())/10000,(1+(mx>=abs(obs[i])-1e-9).sum())/10000])
 out=pd.DataFrame(stats,columns=['period','groups','feature','rho',*a.hero.unique(),'p','p_max'])
 save(out,'scan')
if __name__=='__main__':make();scan()
