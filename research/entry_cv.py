from entry import *
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score,brier_score_loss
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from threadpoolctl import threadpool_limits
d=pd.read_csv(F/'entry.csv')
d['person']=d.match.map(people)
assert not d.person.isna().any()
d['phase1']=np.sin(d.t/30*2*np.pi)
d['phase2']=np.cos(d.t/30*2*np.pi)
d['lag60']=d.lag.clip(upper=60)
d['log_lag']=np.log(1+d.lag60)
d['meet']=(d.al_count>0).astype(int)
d['closing3']=(d.closing>3).astype(int)
d['flow']=((d.closing>3)&(d.al_count==0)).astype(int)
d['past0']=(d.signed<0).astype(int)
d['fight']=d.fight.fillna(130).clip(upper=130)
d['closest']=d[[x+'_camp' for x in lanes]].min(axis=1)
d['diff_lane']=(d.last_lane!=d.lane).astype(int)
d['mid']=d.near.between(15,45).astype(int)
def design():
 base=pd.get_dummies(d[['camp','side','hero','group','minute','nw','prior5','after_lane','diff_lane','log_lag','range0','offset','phase1','phase2']],dtype=float)
 entry=pd.DataFrame()
 for name in ['near','own','incoming','past','dCamp','fight','closest']:
  v=d[name].clip(upper=80)
  entry[name]=v
  for q in [12,25,45]:entry[name+str(q)]=(v-q).clip(lower=0)
 entry['past0']=d.past0
 dyn=d[['closing','closing3','meet','en_count','al_count','ratio','a','e','total_near','ally_near','flow']].fillna(0).copy()
 dyn['closing']=dyn.closing.clip(-10,10)
 for col in ['meet','flow','closing3','al_count','en_count']:
  dyn[col+'d']=dyn[col]*d.near.clip(upper=60)
 snap=entry[[x for x in entry if x.startswith('dCamp')]]
 return {'baseline':base,'camp_dist':pd.concat([base,snap],axis=1),'position':pd.concat([base,entry],axis=1),'wave':pd.concat([base,entry,dyn],axis=1),'wave_only':pd.concat([entry,dyn],axis=1)}
def cv():
 res=[]
 with threadpool_limits(limits=1):
  for target in ['supply','gate20','same20','lh20']:
   y=d[target]
   for label,v in design().items():
    pred=np.full(len(d),np.nan)
    for tr,te in GroupKFold(n_splits=9).split(v,y,d.person):
     model=make_pipeline(StandardScaler(),LogisticRegression(C=.08,max_iter=500))
     model.fit(v.iloc[tr],y.iloc[tr]);pred[te]=model.predict_proba(v.iloc[te])[:,1]
    d[target+'_'+label]=pred
    for name,idx in [('all',d.index),('lane',d.index[d.after_lane==1])]:
     res.append(dict(target=target,features=label,set=name,n=len(idx),auc=roc_auc_score(y.iloc[idx],pred[idx]),brier=brier_score_loss(y.iloc[idx],pred[idx])))
 a=pd.DataFrame(res);export(a,'scores');export(d,'predictions')
 print(a.pivot(index=['set','target'],columns='features',values='auc').round(3))
 print(a.pivot(index=['set','target'],columns='features',values='brier').round(3))
if __name__=='__main__':cv()
