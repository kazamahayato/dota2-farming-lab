from gapcheck import *
a=pd.read_csv(R/'spatial.csv')
for k,b in a.groupby('match'):
 s=int(next(r['slot'] for r in games if int(r['match'])==k))
 m=json.load(open(f'local/games/{k}.json','rb'))
 money=np.array([[float(v['t']),int(v['gold'])] for v in rows(f'local/games/{k}.csv') if int(v['slot'])==s and int(v['reason']) in (13,14) and int(v['gold'])>0])
 for i,r in b.iterrows():
  a.loc[i,'before']=money[(money[:,0]>=r.t-30-.001)&(money[:,0]<r.t-.001),1].sum()
  a.loc[i,'nw']=m['players'][s]['stats']['networthPerMinute'][int(r.minute)]
a['high']=(a.group==pair[0]).astype(int)
a['net_k']=a.nw/1000
a['band']=pd.cut(a.dist,[0,15,25,35,10000],labels=['0-15','15-25','25-35','35+'])
a['both']=a.near15*a.local15
a['delta']=a.total-a.before
a['prior_near']=a.approach.gt(3).astype(int)
v=a[a['mode']=='exit']
x=v[v.group.isin(pair)]
b=x[x.band=='15-25']
write(v[v.band=='15-25'],'middle')
def summary(y,keys):
 return y.groupby(keys,observed=True).agg(n=('local15','size'),games=('match','nunique'),dist=('dist','mean'),ret=('local15','sum'),rate=('local15','mean'),near=('near15','sum'),reach=('near15','mean'),both=('both','sum'),gain=('gain_any4','mean'),closer=('prior_near','mean'),lane=('lane_gold','mean'),jungle=('j_gold','mean'),total=('total','mean'),before=('before','mean'),second=('second30','mean')).reset_index()
write(summary(v,['group','band']),'bands')
write(summary(v[v.band=='15-25'],['group','hero']),'by_hero')
print(summary(v[v.band=='15-25'],'group').round(3).to_string(index=False))
print(summary(x,'group').round(3).to_string(index=False))
print(b.groupby('group')[['dist','path4','gain4','gain_any4','hero4','wave4','joint4','same4','approach','lane_gold','j_gold','before','minute','nw']].mean().round(2).T)
print(b.groupby(['group','prior_near']).local15.agg(['size','sum']))
out=[]
for name,q in [('all',x),('15-25',b),('first',a[(a['mode']=='first')&a.group.isin(pair)&(a.band=='15-25')]),('10-30',x[x.dist.between(10,30)]),('12-22',x[x.dist.between(12,22)]),('18-28',x[x.dist.between(18,28)]),('no_top2',b[~b.match.isin([9143741984,9143779297])]),('no_blink_like',b[b.jump4==0]),('no_96:164',b[b.camp!='96:164']),('no_am',b[b.hero!='敌法师']),('10-25min',b[b.minute.between(10,25)]),('prev_no_contact',b[b.prev5==0])]:
 y=summary(q,'group');y['case']=name;out.append(y)
write(pd.concat(out),'checks')
res=[]
for area,y in [('all',x),('15-25',b),('10-30',x[x.dist.between(10,30)])]:
 for step,rhs in enumerate(['1','hero+side+minute+net_k+dist+I(dist**2)','hero+side+minute+net_k+dist+I(dist**2)+prev5+n_enemy+n_own+ally_closer+foe_closer+approach','hero+camp+minute+net_k+dist+I(dist**2)']):
  q=y.dropna(subset=['approach']) if step==2 else y
  for metric in ['local15','near15','total']:
   fit=sm.wls(metric+' ~ high+'+rhs,q,weights=1/q.groupby('match').match.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':q.match},use_t=True)
   res.append([area,step,metric,len(q),q.match.nunique(),fit.params.high,*fit.conf_int().loc['high']])
stats=pd.DataFrame(res,columns=['area','step','metric','n','games','diff','low','upper'])
write(stats,'adjusted')
print(stats.query('area=="15-25" or metric=="local15"').round(3).to_string(index=False))
for col in ['local15','near15','total']:
 print(col,'leave one match',np.round(np.percentile([b[(b.match!=m)&(b.high==1)][col].mean()-b[(b.match!=m)&(b.high==0)][col].mean() for m in b.match.unique()],[0,100]),3))
print('raw',p.groupby('group')[['to_j','in_j','back','gap']].mean())
print('pre',b.groupby('group').before.mean())
print('radii')
for r in [6,8,10,12,16]:
 print(r,p[(p.max_dist<=r)&(p.proxy==0)&(p.dead==0)&(p.pvp==0)].groupby('group').gap.median().to_dict())
