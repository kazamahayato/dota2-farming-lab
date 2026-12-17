"""Train on 84 matches. Freeze operating points on 17 validation games."""
import os
os.environ['OMP_NUM_THREADS']='4'
from samples import *
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import precision_recall_curve,roc_auc_score,average_precision_score
import json
def load(split):
 return pd.concat([pd.read_parquet(OUT/r['match']/'samples.parquet') for r in rows() if r['split']==split],ignore_index=True)
def subset(z,task):
 if task=='rank':return z[z.ranked],'click'
 if task=='timing':return z[z.d<=320],'imminent'
 return z[z.anchor & (z.d<=320)],'kill'
def cutoff(y,p):
 a,b,c=precision_recall_curve(y,p)
 return float(c[np.argmax((2*a*b/(a+b+1e-10))[:-1])])
def stats(y,p):
 y=np.asarray(y,bool);p=np.asarray(p,bool)
 n=int((y&p).sum())
 return dict(n=len(y),positive=int(y.sum()),tp=n,fp=int(p.sum()-n),fn=int(y.sum()-n),
  precision=n/max(1,int(p.sum())),recall=n/max(1,int(y.sum())),f1=2*n/max(1,int(y.sum()+p.sum())),accuracy=float(np.mean(y==p)))
def choices(d,s):
 # distance tie-break, then id, for all methods
 return d.assign(score=s).sort_values(['score','d','id'],ascending=[False,True,True]).drop_duplicates(['game','f']).click
def encode(model):
 trees=[]
 for stage in model._predictors:
  tree=[]
  for n in stage[0].nodes:
   if n['is_leaf']:tree.append('{0,%.17g}'%n['value'])
   else:tree.append('{%d,%.17g,%d,%d}'%(n['feature_idx']+1,n['num_threshold'],n['left']+1,n['right']+1))
  trees.append('{'+','.join(tree)+'}')
 return '{bias=%.17g,trees={\n%s}}'%(model._baseline_prediction.item(),',\n'.join(trees))
def fit():
 train=load('train');val=load('val')
 policies={};limits={}
 lua=['local models={}']
 for kind in [1,3]:
  for task in ['rank','timing','lethal']:
   name=task+str(kind)
   d,y=subset(train[train.kind==kind],task)
   v,_=subset(val[val.kind==kind],task)
   model=HistGradientBoostingClassifier(max_iter=85,max_leaf_nodes=15,min_samples_leaf=35,l2_regularization=2,learning_rate=.10,early_stopping=False,random_state=21).fit(d[FEATURES],d[y])
   p=model.predict_proba(v[FEATURES])[:,1]
   policies[name]=model
   if task!='rank':limits[name]=cutoff(v[y],p)
   if task=='lethal':limits['margin'+str(kind)]=-cutoff(v[y],-v.margin)
   lua.append('models.'+name+'='+encode(model))
   print(name,len(d),len(v),flush=True)
 lua.append('local limits={'+','.join('%s=%.17g'%i for i in limits.items())+'}')
 lua.append('local features={'+','.join('"'+x+'"' for x in FEATURES)+'}')
 lua.append('return {models=models,limits=limits,features=features}')
 (HERE/'weights.lua').write_text('\n'.join(lua),encoding='ascii')
 return policies,limits
def evaluate(policies,limits,z):
 out={}
 for kind in [1,3]:
  for task in ['rank','timing','lethal']:
   name=task+str(kind)
   d,y=subset(z[z.kind==kind],task)
   p=policies[name].predict_proba(d[FEATURES])[:,1]
   if task=='rank':
    a=choices(d,p)
    out[name]=dict(n=len(a),top1=a.mean(),nearest=choices(d,-d.d).mean(),lowest=choices(d,-d.hp).mean())
   else:
    pred=p>=limits[name]
    out[name]=res=stats(d[y],pred)
    res.update(auc=roc_auc_score(d[y],p),ap=average_precision_score(d[y],p))
    if task=='lethal':
     res['panel']=stats(d[y],d.margin<=0)
     res['tuned']=stats(d[y],d.margin<=limits['margin'+str(kind)])
     b=d.margin.abs()<=40
     res['close']=stats(d[y][b],pred[b])
     res['close_panel']=stats(d[y][b],d.margin[b]<=0)
     res['close_tuned']=stats(d[y][b],d.margin[b]<=limits['margin'+str(kind)])
    else:
     res['simple']=stats(d[y],(d.d<=200)&(d.near==0)&d.age.between(.33,.55))
 return out
if __name__=='__main__':
 assert len(set(r['match'] for r in rows()))==len(rows())==140
 policies,limits=fit()
 results={'thresholds':limits}
 hold=[]
 for split in ['test','external']:
  z=load(split);hold.append(z)
  results[split]=evaluate(policies,limits,z)
 results['pooled']=evaluate(policies,limits,pd.concat(hold,ignore_index=True))
 (HERE/'metrics.json').write_text(json.dumps(results,indent=2))
 print(limits)
 for k,v in results['pooled'].items():
  print(k,{x:round(y,4) if type(y)!=dict else round(y['f1'],4) for x,y in v.items()})


