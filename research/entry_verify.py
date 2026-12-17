from entry import *
import statsmodels.formula.api as sm
pair=['冠绝','传奇']
a=pd.read_csv(F/'outcomes.csv')
d=pd.read_csv(F/'predictions.csv')
a['event']=a.match.astype(str)+'_'+(a.sec+a.delay).apply(lambda z:f'{z:.4f}')
v=a[a.live12==1].merge(d,left_on='event',right_on='id',suffixes=('','_entry'),validate='many_to_one')
assert len(v)==a.live12.sum()
v['from_gate']=norm(v[['next_x','next_y']].values-v[['gx_entry','gy_entry']].values)
v['from_lh']=norm(v[['next_x','next_y']].values-v[['lx','ly']].values)
v['from_j']=norm(v[['next_x','next_y']].values-v[['x_entry','y_entry']].values)
v['close15']=((v.from_gate<=15)&(v.next_lane==v.lane_entry)&(v.complete30==1)).astype(int)
v['far15']=((v.complete30==1)&(v.close15==0)).astype(int)
v['return_orig']=((v.next_lane==v.lane)&(v.complete30==1)).astype(int)
v['inlet']=np.nan
for l,b in pd.read_csv(F/'roads.csv').groupby('lane'):
 tree=cKDTree(b[['x','y']].values)
 q=v[(v.lane_entry==l)&(v.next_lane==l)&v.next_x.notna()]
 v.loc[q.index,'inlet']=(b.arc.values[tree.query(q[['next_x','next_y']].values)[1]]-b.arc.values[tree.query(q[['gx_entry','gy_entry']].values)[1]])*(1-2*q.side)
v['up15']=((v.inlet>15)&(v.complete30==1)).astype(int)
for k,b in v.groupby('match'):
 s=int(next(r['slot'] for r in games if int(r['match'])==k))
 frames=[];ill=set()
 for line in Path(f'local/transition/{k}.txt').read_text().splitlines():
  z=line.split()
  if z[0]=='P':frames.append([float(z[1]),float(z[2+2*s]),float(z[3+2*s])]);continue
  if int(z[2])==s and z[3]=='true' and (z[4]=='true' or not z[6].startswith('npc_dota_hero_')):ill.add(float(z[1]))
 frames=np.array(frames);kills=[]
 for line in Path(f'local/waves/{k}.txt').read_text().splitlines():
  z=line.split()
  if z[0]=='W' and int(z[2])==s:
   t=float(z[1]);p=frames[frames[:,0].searchsorted(t,side='right')-1,1:]
   if t not in ill and norm(p-np.array(z[6:8],float)-.5)<=10:kills.append((t,z[4]+':'+z[5]))
 for i,r in b.iterrows():
  stop=r.sec+(r.next_time if r.complete30==1 else 30)
  v.loc[i,'other_camp']=int(any(r.sec+r.delay-.001<=t<stop and camp!=r.choice for t,camp in kills))
  v.loc[i,'kills_first']=sum(r.sec+r.delay-.001<=t<stop and camp==r.choice for t,camp in kills)
export(v,'linked')
def summary(b):
 return b.groupby('group').agg(n=('match','size'),live=('live12','sum'),neutral=('neutral20','sum'),complete=('complete30','sum'),same=('same30','sum'),start_pct=('live12','mean'),complete_pct=('complete30','mean'),lane=('post_lane','mean'),wild=('post_j','mean'),gold=('post_all','mean'),prev=('pre_all','mean')).reset_index()
u=a[(a.middist==1)&a.group.isin(pair)]
z=v[(v.middist==1)&v.group.isin(pair)]
print(z.groupby(['group','other_camp']).complete30.agg(['sum','size','mean']))
print(z.groupby('group')[['close15','far15','up15','return_orig','other_camp']].sum())
print(z[z.complete30==1].groupby('group').inlet.describe().round(1))
print(z.groupby('group')[['delay','jtime','last15','kills_first','flow_entry','supply','near_entry','other_camp']].mean().round(2).to_string())
print(z.groupby(['group','flow_entry']).complete30.agg(['size','sum','mean']))
print(z.groupby(['group','supply']).complete30.agg(['size','sum','mean']))
res=[]
for name,q in [('all',a),('8-20',a[a.near<=20]),('20-60',a[a.middist==1]),('20-40',a[(a.near>20)&(a.near<=40)]),('40-60',a[(a.near>40)&(a.near<=60)]),('15-45',a[a.near.between(15,45)]),('25-55',a[a.near.between(25,55)]),('20-60_no_contact',u[u.prior5==0]),('20-60_no_top2',u[~u.match.isin([9143741984,9143779297])]),('20-60_close',u[u.dist<=20]),('20-60_far_enemy',u[u.opp>15])]:
 y=summary(q);y['case']=name;res.append(y)
export(pd.concat(res),'summary')
stats=[]
for name,q in [('all',a[a.group.isin(pair)&a.near.notna()]),('mid',u),('entered',z)]:
 for step,rhs in enumerate(['1','hero+side+minute+nw+dist+options+mobs+near+flow+opp16+mate16+prior5','hero+camp+minute+dist+near+opp16+mate16+prior5']):
  for col in ['live12','complete30','post_all']:
   if col=='live12' and name=='entered':continue
   q=q.dropna(subset=[col])
   m=sm.wls(col+' ~ high+'+rhs,q,weights=1/q.groupby('match').sec.transform('size'),missing='drop').fit(cov_type='cluster',cov_kwds={'groups':q.match},use_t=True)
   stats.append([name,step,col,len(q),m.params.high,*m.conf_int().loc['high']])
s=pd.DataFrame(stats,columns=['case','step','metric','n','diff','low','upper']);export(s,'models')
print(s[(s.step==1)|(s['case']=='mid')].round(3).to_string(index=False))
print(summary(a[a.middist==1]).round(3).to_string(index=False))
for q in [u,z]:
 print('leave one out',np.round(np.percentile([q[(q.match!=m)&(q.high==1)].complete30.mean()-q[(q.match!=m)&(q.high==0)].complete30.mean() for m in q.match.unique()],[0,100]),3))


