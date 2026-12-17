"""Frozen model diagnostics. Never use true event categories to choose the next action."""
from evaluate import *
from collections import Counter
pred=pd.read_parquet(HERE/'heldout.parquet')
selected=(HERE/'chosen.txt').read_text().strip()
manifest=pd.read_csv(HERE/'splits.csv')
assert manifest.match.nunique()==140 and pred.match.nunique()==39
assert not pred.duplicated(['match','t']).any()
print(manifest.groupby(['split','side']).agg(matches=('n','size'),n=('n','sum')).to_string())
print('players',len(set(player(r) for r in rows())),sum(player(r).startswith('masked') for r in rows()))
print('ranks',manifest.groupby(['rank','split']).size().unstack().to_string())
print('frozen model',selected)
for f in ['act','res']:
 print(pd.crosstab(pred[f],pred[selected+'_'+f]).to_string())
print('scores')
for name,g in [('all',pred),('quiet',pred[pred.quiet]),('travel',pred[pred.travel]),('reverse',pred[pred.reverse]),('off',pred[pred.zone==2]),('safe',pred[pred.zone==0])]:
 print(name,len(g),g.match.nunique(),(g.res==g[selected+'_res']).mean(),g[[selected+'_10','stationary_10','inertia_10','pred_move10']].mean().round(1).to_dict(),g.heading10.mean())
def past_gold(m,t):
 e=pd.read_parquet(OUT/str(m)/'E.parquet').sort_values(['t','tick'])
 ts=[e.t.to_numpy()[e[col].diff().fillna(0)>0] for col in ['lane','neutral']]
 recency=np.stack([t-np.r_[-1000,u][np.searchsorted(u,t,side='right')] for u in ts],1)
 arrive=np.stack([np.r_[u,np.inf][np.searchsorted(u,t,side='right')]-t for u in ts],1)
 return np.where(recency.min(1)<=6,1+recency.argmin(1),0),recency.min(1),arrive.min(1)
parts=[]
for m,g in pred.groupby('match'):
 x=g.copy();x['past'],x['since'],x['until']=past_gold(m,g.t.to_numpy())
 parts.append(x)
p=pd.concat(parts)
p['guess']=np.where(p.p1>p.p2,1,2)
p['correct']=p.guess==p.res
p['top']=p[selected+'_res']==p.res
p['change']=p.res!=p.past
p['switch_prob']=np.where(p.past==1,p.p2,p.p1)/(p.p2+p.p1)
p['pickchange']=p.guess!=p.past
diag=[]
for tag,z in [('all',p),('waiting',p[p['until']>=5]),('long',p[p.travel]),('off',p[p.zone==2]),('no_recent',p[p.quiet])]:
 z=z[(z.past!=0)&(z.res!=0)]
 for a,b in [(1,2),(2,1),(1,1),(2,2),(0,0)]:
  x=z[(z.past==a)&(z.res==b)] if a else z
  if len(x):diag.append(dict(subset=tag,previous=a,future=b,games=x.match.nunique(),n=len(x),binary=x.correct.mean(),top1=x.top.mean(),keep=1-x.change.mean(),pct_switch=x.pickchange.mean()))
df=pd.DataFrame(diag)
df.to_csv(HERE/'switch.csv',index=False,float_format='%.5f')
print(df.query("subset in ['all','waiting']").round(3).to_string(index=False))
# A stricter readout. Each observed break in resource income contributes at most one timestamp.
x=p[(p.since<1)&(p.until>=3)&(p.res!=0)&(p.past!=0)].copy()
print('at last gold, at least 3s gap',len(x), x.match.nunique(),x.correct.mean(),1-x.change.mean())
print(x.groupby(['past','res']).agg(n=('match','size'),games=('match','nunique'),acc=('correct','mean'),top=('top','mean')).to_string())
x[['match','t','past','res','since','until','p0','p1','p2','guess','correct','top','zone']].to_csv(HERE/'separated.csv',index=False,float_format='%.4f')
# Physically capped momentum extrapolation tuned on validation only.
def v(d):
 vel=d['x'][d['gid'],d['idx']+59,10:12]*350
 return vel*np.minimum(1,350/np.maximum(1,np.linalg.norm(vel,axis=1,keepdims=True)))
dev=load('val')[0]
a=np.arange(0,6.01,.1)
mult=a[np.argmin([np.linalg.norm(dev['y']-k*v(dev)[:,None],axis=2).mean(0) for k in a],axis=0)]
arr=[]
for key in ['test','external']:
 d=load(key)[0]
 arr.append(np.linalg.norm(d['y']-mult[None,:,None]*v(d)[:,None],axis=2))
err=np.concatenate(arr)
print('capped',mult,err.mean(0))
print('delay',pred[pred.quiet].shape)
print('grid',pd.crosstab(pred.zone,pred.side))
print('full counts',manifest.orders.sum(),manifest.n.sum())

