from rescan_stats import *
def follow():
 z=pd.read_csv(O/'to_camp.csv')
 data=[]
 for r in games:
  k=int(r['match']);s=int(r['slot']);pos=herotrack(k)
  for row in z[z.match==k].itertuples(index=False):
   q=np.array([row.cx,row.cy])+.5;t=row.t
   d=row._asdict()
   for sec in [1,2,3,4]:
    p=pos(t-sec)[s]
    d['pre'+str(sec)]=norm(q-p)-norm(q-pos(t)[s]) if p[0]>0 else np.nan
    if sec==2:d.update(pre_x=p[0],pre_y=p[1])
   d.update(lead=float(d['pre2']>0),lead1=float(d['pre2']>1),lag1=float(d['pre2']< -1))
   data.append(d)
 y=pd.DataFrame(data)
 assert np.nanmax(abs(y.before-y.pre2))<.0001
 save(y,'approach')
 cols=['pre1','pre2','pre3','pre4','first_to_hit','hit_to_kill','direct','gap','nearest','target']
 vals=[]
 for name,w in [('all',y),('quiet',y[y.pvp==0]),('alive',y[y.present]),('short',y[y.target<=22]),('nearby',y[y.nearest.between(10,18)]),('under30s',y[y.gap<=30]),('closest',y[y.closest==1]),('no_mk',y[y.hero!='齐天大圣'])]:
  g=w.groupby(['group','match'])
  m=g[cols].median().join(g[['lead','lead1','lag1']].mean()).reset_index()
  tab=m.groupby('group').median().loc[order].drop(columns='match')
  tab['n']=m.groupby('group').size();tab['positive']=m[m.pre2>0].groupby('group').size()
  tab['subset']=name;vals.append(tab.reset_index())
 save(pd.concat(vals),'subsets')
 print(pd.concat(vals).query("group in ['传奇','冠绝'] or subset=='all'").round(2).to_string())
 q=pd.read_csv(O/'verification_game.csv').set_index('match').join(y.groupby('match')[['pre1','pre3','pre4']].median()).join(y.groupby('match')[['lead','lead1','lag1']].mean())
 use=q[q.code<4].sort_values(['hero','code'])
 fields=[c for c in q.columns if c not in ['group','code','start','hero'] and use[c].notna().all() and use[c].nunique()>1]
 vals=rankdata(use[fields].values.reshape(3,12,-1),axis=1)-6.5
 vals/=np.maximum(np.linalg.norm(vals,axis=1,keepdims=True),1e-10)
 rank=np.repeat(np.arange(4)-1.5,3);rank/=np.linalg.norm(rank)
 effect=rank@vals;obs=effect.mean(axis=0)
 perm=np.random.default_rng(31514).random((50000,3,12)).argsort(axis=2)
 with threadpool_limits(limits=1):out=rank[perm].reshape(-1,36)@vals.reshape(36,-1)/3
 raw=(1+(abs(out)>=abs(obs)-1e-10).sum(axis=0))/(len(out)+1)
 adj=(1+(abs(out).max(axis=1)[:,None]>=abs(obs)-1e-10).sum(axis=0))/(len(out)+1)
 res=pd.DataFrame(effect.T,index=fields,columns=sorted(use.hero.unique()));res['rho']=obs;res['p']=raw;res['adj']=adj
 res=res.join(q.groupby('group')[fields].median().loc[order].T).sort_values('p').reset_index(names='field')
 print(len(fields));print(res[res.field.isin(['LJ_gap','LJ_first_to_hit','LJ_hit_to_kill','LJ_direct','LJ_walk','JL_gap','before','pre1','pre3','pre4','lead','lag1','extra','nearest','target','verified15','JL_direct','mean_closest','LJ_quiet_gap'])].round(4).to_string(index=False));save(res,'followup')
if __name__=='__main__':follow()
