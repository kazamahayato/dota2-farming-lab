from laststep import *
from scipy.stats import rankdata
def prepare():
 e=pd.read_csv(D/'events.csv');w=pd.read_csv(D/'windows.csv').query('start==600')
 e=e.merge(w[['match','t','d_home','d_near','enter8','local','near_side','move','lastdist','post_jump','camp_side','first_range','enter6','enter10']],validate='one_to_one')
 att=pd.read_csv(H/'attacks.csv').query('own==1 and direct==1')
 rows=[];demo=[]
 for r in games:
  k=int(r['match']);s=int(r['slot']);pos=herotrack(k);log=att[att.match==k]
  for v in e[e.match==k].itertuples(index=False):
   t=v.t;end=t+v.first_to_hit;c=np.array([v.cx,v.cy])+.5
   a=log[(log.t>t+.10)&(log.t<end-.001)].copy()
   if len(a):a=a[[norm(pos(x)[s]-[v.x,v.y])<=9 for x in a.t]]
   close=a[a.amount>=30]
   last=max(a.t,default=t)
   rec=v._asdict()
   rec.update(back=int(v.before < -1),forward=int(v.before>1),last=last-t,continued=int(len(a)>0),strong=int(len(close)>0),denied=int(((a.friend==1)&(a.left==0)).any()),siege=int(a.target.str.contains('siege').any()),hit_net=end-last,stand_net=norm(pos(last-2)[s]-c)-norm(pos(last)[s]-c),excess=v.move-v.lastdist,eff=v.lastdist/max(.001,v.move),near_time=v.first_to_hit-v.enter8)
   dt=np.r_[np.arange(0,v.first_to_hit,.2),v.first_to_hit]
   p=np.array([pos(t+d)[s] for d in dt])
   for rad in [4,6,8]:
    ii=np.where(norm(p-[v.x,v.y])<=rad)[0]
    leave=dt[ii[-1]] if len(ii) else 0
    rec['stay'+str(rad)]=leave;rec['route'+str(rad)]=v.first_to_hit-leave
   if (k==9143742659 and abs(t-635.83)<.1) or (k==9143666658 and abs(t-1058.87)<.1):
    for d in np.r_[np.arange(-2,0,.2),dt]:
     p0=pos(t+d)[s];demo.append(dict(match=k,t=t,dt=d,group=v.group,x=p0[0],y=p0[1],cx=c[0],cy=c[1],lx=v.x,ly=v.y,dist=norm(p0-c)))
   rows.append(rec)
 z=pd.DataFrame(rows);out(z,'detail');out(pd.DataFrame(demo),'demo');return z
def results(z):
 fields='before stand_net standing toward_death relative creep_move close_pre local travel after2 prev_to_final first_to_hit hit_net stay4 stay6 stay8 route4 route6 route8 enter8 near_time d_home d_near target distpre excess eff'.split()
 rates='back forward clear continued strong denied siege camp_side near_side post_jump'.split()
 key=['hero','match','group','code']
 q=z.groupby(key)[fields].median().join(z.groupby(key)[rates].mean()).reset_index()
 out(q,'game')
 print(q.groupby('group')[fields].median().loc[order].T.round(2).to_string())
 print(z.groupby('group')[rates].sum().loc[order].T.to_string())
 print(q.groupby('group')[rates].mean().loc[order].T.round(2).to_string())
 d=q[q.code<4].sort_values(['hero','code'])
 cols=[f for f in fields+rates if d[f].notna().all()]
 X=rankdata(d[cols].values.reshape(3,12,-1),axis=1)-6.5
 X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-10)
 rank=np.repeat(np.arange(4)-1.5,3);rank/=np.linalg.norm(rank)
 eff=rank@X;obs=eff.mean(axis=0)
 perm=np.random.default_rng(145).random((50000,3,12)).argsort(axis=2)
 with threadpool_limits(limits=1):sim=rank[perm].reshape(-1,36)@X.reshape(36,-1)/3
 raw=(1+(abs(sim)>=abs(obs)-1e-10).sum(axis=0))/(len(sim)+1)
 adj=(1+(abs(sim).max(axis=1)[:,None]>=abs(obs)-1e-10).sum(axis=0))/(len(sim)+1)
 res=pd.DataFrame(eff.T,index=cols,columns=sorted(d.hero.unique()));res['rho']=obs;res['p']=raw;res['adj']=adj
 res=res.sort_values('p').reset_index(names='field');out(res,'tests')
 print(len(cols));print(res.head(16).round(4).to_string(index=False))
 tabs=[]
 for label,sub in [('all',z),('no_more',z[z.continued==0]),('clear',z[z.clear==1]),('only',z[(z.clear==1)&(z.continued==0)&(z.pvp==0)]),('single',z[(z.single==1)&(z.ambiguous==0)&(z.jump<2)]),('10to20',z[z.target.between(10,20)]),('closest',z[z.closest==1]),('direct',z[(z.jump<2)&(z.post_jump==0)]),('near',z[z.first_range<=6])]:
  m=sub.groupby(['group','match'])[fields].median().groupby('group').median()
  m=m.join(sub.groupby('group').agg(n=('t','size'),games=('match','nunique'),away=('back','mean'),camp_side=('camp_side','mean')))
  m['sample']=label;tabs.append(m.reset_index())
 f=pd.concat(tabs);out(f,'checks')
 print(f[f.group.isin(['传奇','冠绝'])][['sample','group','n','games','away','before','camp_side','first_to_hit','stay6','route6','target','enter8','near_time']].round(2).to_string(index=False))
if __name__=='__main__':results(prepare())
