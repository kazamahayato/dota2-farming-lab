from hp_data import *
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score,brier_score_loss
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from threadpoolctl import threadpool_limits
d=pd.read_csv(H/'before_after.csv')
d=d[(d.an_pre>0)&(d.en_pre>0)].copy()
d['low']=d.alow_pre>0;d['equal']=d.an_pre==d.en_pre
d['other']=d.others_e-d.others_a;d['net_out']=d.attack_dmg-d.deny_dmg
d['counter']=d.net10.gt(0)
d['tie']=d.net10==0
d['effect']=d.net10-d.net_pre
d['same']=d.net10.abs()<=200
d['hold']=d.same&(d.both_dead==0)
savehp(d,'focus')
a=d[d.minute<10];b=a[a.bracket=='balanced']
def tab(y,group):
 return y.groupby(group,observed=True).agg(n=('sec','size'),matches=('match','nunique'),a=('an_pre','mean'),e=('en_pre','mean'),pre=('net_pre','mean'),five=('net5','mean'),ten=('net10','mean'),abs10=('abs10','median'),close=('same','mean'),alive_equal=('hold','mean'),lh=('attack_lh','mean'),dn=('deny_lh','mean'),first_ally=('initial_friendly','mean'),deny_n=('deny_any','sum'),deny_rate=('deny_any','mean'),nonkill=('nonkill_ally','mean'),damage_enemy=('attack_dmg','mean'),damage_ally=('deny_dmg','mean'),others=('other','mean'),counter=('counter','mean'),new=('move','count'),moved=('move','mean'),abs_move=('abs_move','median'),stay=('stay','mean'),push=('push','mean')).reset_index()
savehp(tab(d,['stage','group','bracket']),'by_stage')
savehp(tab(d,['stage','group']),'all_states')
savehp(tab(a[a.equal],'bracket'),'equal_count')
savehp(tab(b,'group'),'balanced')
savehp(tab(b,['group','hero']),'balanced_hero')
savehp(tab(b,['group','match']),'balanced_match')
cases=[]
for name,y in [('100',a[a.net_pre.abs()<=100]),('200',b),('300',a[a.net_pre.abs()<=300]),('400',a[a.net_pre.abs()<=400]),('equal',b[b.equal]),('wounded',b[b.low]),('unique',b[b.unique==1]),('gap12',b[b.gap>=12]),('first_enemy',b[b.first_ally==0]),('no_pvp',b[b.pvp==0]),('clash',b[b.separation<6]),('full4',b[(b.an_pre==4)&(b.en_pre==4)])]:
 tmp=tab(y,'group');tmp['case']=name;cases.append(tmp)
res=pd.concat(cases);savehp(res,'checks')
print(res.pivot(index='case',columns='group',values='deny_rate').round(2))
print(tab(a[a.equal],'bracket').round(2).to_string(index=False))
for gr in ['职业','冠绝','传奇']:
 w=b[b.group==gr]; print(gr,w.match.nunique(),w.groupby('match').deny_any.mean().mean(),[round(u,3) for u in np.percentile([w[w.match!=m].deny_any.mean() for m in w.match.unique()],[0,100])])
# Independent first-clash sampling, no conditioning on whether the carry intervened afterwards.
c=pd.read_csv(H/'waves.csv');c=c[c['mode']=='clash'].copy()
c['sidelead']=(c.net10>0).astype(int);c['person']=c.match.map(people)
c['positive']=(c.net0>0).astype(int);c['low_a']=c.alow/c.a0;c['low_e']=c.elow/c.e0
c['da']=c.ahp0/c.amax;c['de']=c.ehp0/c.emax
c['predist']=c.dist.clip(0,12);c['mate']=c.mate.clip(0,35);c['foe']=c.foe.clip(0,35)
c['opening']=np.minimum(c.minute,12)
base=pd.get_dummies(c[['hero','group','side','lane','arc','dist','predist','minute','opening','nw','mate','foe','prior']],dtype=float)
counts=c[['a0','e0','count0','asiege','esiege']]
hp=c[['ahp0','ehp0','balance0','da','de','low_a','low_e','positive']]
scores=[]
with threadpool_limits(limits=1):
 for target in ['engage','sidelead','push']:
  for name,df in [('pos',base),('counts',pd.concat([base,counts],axis=1)),('health',pd.concat([base,counts,hp],axis=1))]:
   y=c[target];pred=np.full(len(c),np.nan)
   for train,test in GroupKFold(n_splits=9).split(df,y,c.person):
    model=make_pipeline(StandardScaler(),LogisticRegression(C=.1,max_iter=400))
    model.fit(df.iloc[train],y.iloc[train]);pred[test]=model.predict_proba(df.iloc[test])[:,1]
   c[target+'_'+name]=pred
   for label,mask in [('all',np.ones(len(c),bool)),('early',c.minute<10),('equal',c.a0==c.e0)]:
    scores.append(dict(target=target,model=name,scope=label,n=mask.sum(),auc=roc_auc_score(y[mask],pred[mask]),brier=brier_score_loss(y[mask],pred[mask])))
res=pd.DataFrame(scores);savehp(res,'predict');savehp(c,'clash')
print(res.pivot(index=['target','scope'],columns='model',values='auc').round(3))
print('unique',c.person.nunique())
