"""Match-clustered descriptive estimates and held-out prediction. No causal claim."""
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score
from measure import here,cache
m,w,t=[pd.read_csv(here/(f+'.csv')) for f in ['matches','waves','touches']]
u=m[m.role==1]
w=w[(w.full==1)&w.meet_time.between(600,900,inclusive='left')]
safe=w[w.safe==1]
p=t[t.paired==1].copy()
q=p[p.quiet==1].copy()
after=q[q.first_after_end>0].copy()
a=q[(q.pre_hit==0)&(q.next_from_hit>0)].copy()
a['by20']=a.first_dt.le(20).astype(int)
def intervals(x,y='respond',n=3000):
 v=x.groupby('match')[y].agg(['sum','count']).to_numpy()
 sample=np.random.default_rng(711).choice(v,size=(n,len(v)),axis=0).sum(1)
 return np.quantile(sample[:,0]/sample[:,1],[.025,.975])
def delta(x,c,y,op):
 # Resample whole games, retaining outcomes with observed values.
 b=x.dropna(subset=[c,y]);g=b.match.unique();rng=np.random.default_rng(117)
 vals=[(row[c].to_numpy(),row[y].to_numpy()) for _,row in b.groupby('match')]
 r=[]
 for _ in range(1800):
  ind=rng.integers(0,len(g),len(g))
  z,h=np.concatenate([vals[i] for i in ind],axis=1)
  if z.min()==z.max():continue
  r.append(op(h[z==1])-op(h[z==0]))
 return np.quantile(r,[.025,.975])
def predict(v,target,features):
 y=v[target].to_numpy()
 pred=np.zeros((len(v),len(features)+1))
 for tr,te in GroupKFold(5).split(v,y,v.match):
  pred[te,0]=y[tr].mean()
  for j,ff in enumerate(features,1):
   z=v[ff].to_numpy()
   model=make_pipeline(StandardScaler(),LogisticRegression(C=.25))
   model.fit(z[tr],y[tr]);pred[te,j]=model.predict_proba(z[te])[:,1]
 risk=(pred-y[:,None])**2
 return risk.mean(0),[round(roc_auc_score(y,x),3) for x in pred.T],pred
def report():
 print('valid games',len(u),'new saved',len(list(cache.glob('*.raw'))),'games processed',len(m),'new usable',len(u[u.original==0]),'roles',m.role.value_counts().to_dict())
 print(u['rank'].value_counts(),u[['logged','matched','unique','unassigned','paid','confirmed']].sum(),t.status.value_counts())
 samples=[('all',w),('safe',safe),('full-pair',p),('no-pvp-before',p[p.quiet_at_hit==1]),('until10',p[p.shortquiet==1]),('until30',q),('until60',p[p.quiet60==1]),('immortal',q[q['rank']=='冠绝']),('new',q[q.original==0]),('close',q[q.paireddist<=600])]
 table=[]
 for name,x in samples:
  lo,hi=intervals(x)
  table.append(dict(name=name,games=x.match.nunique(),n=len(x),count=int(x.respond.sum()),rate=x.respond.mean(),lo=lo,hi=hi,twice=x.clear2.mean(),any=x.any_source.mean(),near=x.present.mean(),wide=x.broad.mean(),strict=x.unique_response.mean(),overlap=x.overlap.mean() if 'overlap' in x else np.nan))
 results=pd.DataFrame(table)
 results.to_csv(here/'rates.csv',index=False,float_format='%.5f')
 print(results.round(3).to_string(index=False))
 print('first roles',q.respond_role.value_counts().to_dict(),'nfirst',q.respond.sum(),'multi',(q.n_responders>1).sum(),'prev repeats',q.same_prev.sum(),q.same_prev.count())
 print('Attacked first/before end/after',q.pre_hit.sum(),q.respond.sum()-q.pre_hit.sum()-len(after),len(after),'overlap+-1',q.overlap.sum())
 print('after',after[['first_dt','first_after_end','from_hit','am_dist_at_def','from_t1']].quantile([.25,.5,.75]).round(1).to_string())
 print('next seen',q.next_time.count(),'early',q.early.sum(),'attack+next',q[q.respond==1].next_time.count())
 print('dist',q.groupby(pd.cut(q.def_dist,[0,2000,4000,6000,1e5]),observed=True).agg(n=('match','size'),r=('respond','mean'),early=('early','mean')))
 print('eligible',len(a),'early',a.early.sum(),'after next',(a.first_dt>=a.next_from_hit).sum())
 for c in ['early','by20']:
  print(c,a.groupby(c).agg(n=('match','size'),shift_count=('shift','count'),shift=('shift','median'),gapcount=('gap','count'),back=('back60','mean'),gap=('gap','median'),retouch=('first_retouch','median'),jungle_gap=('jungle_gap','mean'),jg30=('jungle30','mean'),jg60=('jungle60','mean'),lane30=('lane30','mean'),next=('next_from_hit','median')).round(2).to_string())
  for field,op in [('shift',np.median),('gap',np.median),('jungle_gap',np.mean),('jungle30',np.mean)]:print('diff intervals',c,field,delta(a,c,field,op).round(2))
 ff=['def_dist','prior_known','safe','rel','tower','ally_hp','ally_n','enemy_n']
 for name,subset in [('at_hit',p[p.quiet_at_hit==1]),('quiet',q)]:
  v=subset[subset.pre5==0].copy()
  scores,auc,prob=predict(v,'late5',[ff,ff+['hits5','actual5']])
  print('test',name,len(v),v.match.nunique(),v.late5.mean(),scores.round(4),auc)
  v['base']=prob[:,0];v['state']=prob[:,1];v['actions']=prob[:,2]
  for x,y in [('base','state'),('state','actions')]:
   diff=(v[y]-v.late5)**2-(v[x]-v.late5)**2
   groups=diff.groupby(v.match).agg(['sum','count']).to_numpy()
   boot=np.random.default_rng(441).choice(groups,size=(3000,len(groups)),axis=0).sum(1)
   print('Brier difference',y,'minus',x,diff.mean(),np.quantile(boot[:,0]/boot[:,1],[.025,.975]))
  v[['match','t','late5','base','state','actions']].to_csv(here/('prediction_'+name+'.csv'),index=False,float_format='%.5f')
if __name__=='__main__':report()

