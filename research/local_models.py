from micro_stats import *
a=pd.read_csv(O/'pairs.csv').query('period==1 and low>0').copy()
a['minute']=a.t//60
a['range2']=(a.db0<=2).astype(int)
a['diff']=a.db0-a.da0
a['foe10']=(a.foe<=10).astype(int);a['mate10']=(a.mate<=10).astype(int)
a['zone']=pd.cut(a.axis,[-100,0,1/3,2/3,1,100],labels=False)
a['gold_k']=a.gold_hero/1000
a['near']=a.db0.clip(upper=6)
a['first']=a.da0.clip(upper=6)
a['multi2']=(a.multi>1).astype(int)
base='C(hero)+C(minute)+C(lane)+C(zone)+both+ally_n+enemy_n+foe10+mate10+multi2'
sp=' + first + near + ab0'
hp=' + low + blood0 + bmax'
def fit(x,lhs,ctrl,key):
 f=sm.wls(lhs+' ~ '+ctrl,x,weights=1/x.groupby('match').match.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':x.person})
 return [f.params[key],*f.conf_int().loc[key]]
result=[]
for name,b in [('five',a),('ladder',a[a['rank']<4]),('strict',a[(a.multi==1)&(a.candidates==1)&(a.hero_dist<=8)]),('safe',a[a.lane=='safe'])]:
 for j,formula in enumerate(['C(hero)+C(minute)',base+sp,base+sp+hp,base+sp+hp+' + gold_k']):
  result.append([name,j,'rank',len(b),*fit(b,'quick','rank+'+formula,'rank')])
 for key in ['near','first','ab0','blood0','gold_k']:
  result.append([name,4,key,len(b),*fit(b,'quick','rank+'+base+sp+hp+' + gold_k',key)])
 for key in ['near','range2','diff']:
  result.append([name,5,key,len(b),*fit(b,key,'rank+'+base+'+ab0','rank')])
res=pd.DataFrame(result,columns=['sample','model','term','n','estimate','lo','hi']);output(res,'local_models')
print(res[res['sample'].isin(['five','ladder'])].round(3).to_string(index=False))
print(a.groupby('group')[['range2','next_is_b']].mean().loc[G]);print(a.groupby('group').agg(pairs=('match','size'),count=('match','nunique')))
print(a[a.multi==1].groupby('group').quick.mean())
print(a.groupby(['group','match']).db0.median().groupby(level=0).median())
print(a.groupby([a.db0<=2,a.blood0<=.25]).quick.agg(['size','mean']))
output(a.groupby(['hero','group']).agg(n=('match','size'),p=('quick','mean'),A=('da0','median'),B=('db0','median'),AB=('ab0','median'),hp=('blood0','median')).reset_index(),'by_hero')
