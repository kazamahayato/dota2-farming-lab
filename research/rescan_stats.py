from rescan import *
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits
order=['传奇','万古','超凡','冠绝','职业']
a=pd.read_csv(O/'seconds.csv.gz')
def moving(v,w):return np.lib.stride_tricks.sliding_window_view(np.asarray(v),w).sum(axis=1)
def metrics(v):
 d=v[v.alive]
 gold=v.gold.values;lh=v.lh.values;hit=v.hit.values
 n=len(d)
 nearby=d.near<=6;outer=d.near>12
 lone=d.mate>16
 both=(moving(v.lane_lh,30)>0)&(moving(v.wild_lh,30)>0)
 d30=moving(v.lh,30)
 a10=moving(v.alive,10)==10
 e10=moving(v.lh,10)[a10]
 event=np.where(v.lh>0)[0];ty=v.lane_lh.values[event]>0;gap=np.diff(event)
 cash=np.where(v.gold>0)[0]
 ans=dict(near=nearby.mean(),far=outer.mean(),available=d.available.mean(),near_lane=(d.lane<=6).mean(),near_camp=(d.wild<=6).mean(),empty_visit=((d.camp<=6)&d['empty']).mean(),alone=lone.mean(),compete=((d.mate_lane+d.mate_wild)>0).mean(),solo_hit=(lone&d.hit).mean(),contact=d.pvp.mean(),farm_during_team=d.hit[d.team==1].mean(),
 hit_time=d.hit.mean(),lane_time=(d.lane_hit>0).mean(),wild_time=(d.wild_hit>0).mean(),near_idle=(nearby&~d.hit).mean(),far_still=(outer&(d.move<.5)).mean(),move_idle=d.move[~d.hit].clip(upper=4).mean(),multi=(d.lh>=2).sum()/max(1,(d.lh>0).sum()),hits_per_kill=(d.lane_hit+d.wild_hit).sum()/max(1,d.lh.sum()),kills_per_active=d.lh.sum()/max(1,d.hit.sum()),cash_per_active=d.gold.sum()/max(1,d.hit.sum()),
 both30=both.mean(),blank30=(d30==0).mean(),productive10=(e10>=3).mean(),blank10=(e10==0).mean(),bottom30=np.quantile(d30,.25),upper30=np.quantile(d30,.75),switch15=((ty[1:]!=ty[:-1])&(gap<=15)).sum()*60/n,same15=((ty[1:]==ty[:-1])&(gap<=15)).sum()*60/n,active_runs=(np.diff(np.r_[0,hit])>0).sum()*60/n,
 gpm=gold.sum()*60/len(v),real_rate=lh.sum()*60/len(v),alive=v.alive.mean(),nw=v.nw.iloc[0])
 return ans
def test(b,it=50000):
 c=b[b.group!='职业'].copy()
 c=c.sort_values(['hero','code','match'])
 fields=[k for k in metrics(a.iloc[600:1200]) if k not in ['gpm','real_rate','alive','nw']]
 assert len(c)==36 and not c[fields].isna().any().any()
 X=c[fields].values.reshape(3,12,-1)
 vals=rankdata(X,axis=1)-6.5
 vals/=np.maximum(np.linalg.norm(vals,axis=1,keepdims=True),1e-10)
 rank=np.repeat(np.arange(4)-1.5,3);rank/=np.linalg.norm(rank)
 effect=(rank@vals);obs=effect.mean(axis=0)
 perm=np.random.default_rng(31514).random((it,3,12)).argsort(axis=2)
 with threadpool_limits(limits=1):out=rank[perm].reshape(it,36)@vals.reshape(36,-1)/3
 raw=(1+(abs(out)>=abs(obs)-1e-10).sum(axis=0))/(it+1)
 adj=(1+(abs(out).max(axis=1)[:,None]>=abs(obs)-1e-10).sum(axis=0))/(it+1)
 w=pd.DataFrame(effect.T,index=fields,columns=sorted(c.hero.unique()));w['rho']=obs;w['p']=raw;w['adj']=adj
 w=w.join(b.groupby('group')[fields].median().loc[order].T)
 return w.sort_values(['adj','p']).reset_index(names='measure')
if __name__=='__main__':
 arr=[];tables=[]
 for lo,hi in [(600,1200),(300,600),(1200,1500)]:
  b=pd.DataFrame([dict(match=k,group=v.group.iloc[0],hero=v.hero.iloc[0],code=order.index(v.group.iloc[0]),start=lo,**metrics(v)) for k,v in a[(a.t>=lo)&(a.t<hi)].groupby('match')])
  arr.append(b);w=test(b);w['start']=lo;tables.append(w)
  print(w.head(12 if lo==600 else 5).round(4).to_string(index=False))
 save(pd.concat(arr),'per_game')
 save(pd.concat(tables),'screen')
