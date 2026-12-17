"""Link batches to nearby unit deaths. Time and proximity are evidence, not proof of ownership."""
from storage import *
def residuals():
 a=pd.read_csv(HERE/'gold_batches.csv')
 inv=pd.read_csv(HERE/'item_timeline.csv')
 bills=pd.read_csv(HERE/'wallet_changes.csv')
 audit=[];samples=[];items=[]
 rng=np.random.default_rng(147)
 for r in pd.read_csv(HERE/'manifest.csv').itertuples():
  m=r.match
  u=read(m,'U').drop_duplicates('handle')
  p=pd.read_parquet(CACHE/str(m)/'P.parquet',filters=[('life','!=',0)]).drop_duplicates('handle').merge(u[['handle','team','name','kind','gold_min','gold_max']])
  e=read(m,'E');lh=e.lh.diff().fillna(0);h=read(m,'H')
  x=a[a.match==m]
  for z in x[(x.source=='neutral')&(x['diff']!=0)].itertuples():
   q=p[(abs(p.t-z.t)<.001)&(p.kind=='N')]
   hero=h.iloc[(h.t-z.t).abs().argmin()]
   q=q[np.hypot(q.x-hero.x,q.y-hero.y)<12]
   sk=q[q.name.str.contains('skeleton')]
   increase=lh.iloc[(e.t-z.t).abs().argmin()]
   ok=len(sk)>0 and sk.gold_min.sum()<=z.diff<=sk.gold_max.sum() and increase>=len(sk)+z.n
   audit.append(dict(match=m,t=z.t,gap=z.diff,lh_change=increase,logged=z.n,skeletons=len(sk),compatible=ok,nearby='|'.join(q.name)))
  for src,kind in [('lane','LS'),('neutral','N')]:
   for start in [0,600]:
    sub=x[(x.source==src)&(x['diff']==0)&(x.n==1)&(x.t>=start)&(x.t<start+600)]
    if not len(sub):continue
    z=sub.iloc[rng.integers(len(sub))]
    hero=h.iloc[(h.t-z.t).abs().argmin()]
    q=p[(abs(p.t-z.t)<.001)&p.kind.isin(list(kind))&(p.team!=r.slot//5+2)]
    q=q[np.hypot(q.x-hero.x,q.y-hero.y)<12]
    samples.append(dict(match=m,side=r.slot//5,start=start,source=src,t=z.t,gold=z.server_gold,n_near=len(q),names='|'.join(q.name),handles='|'.join(map(str,q.handle))))
  v=inv[(inv.match==m)&(inv.source=='itemPurchases')]
  ii=read(m,'I')
  for z in bills[(bills.match==m)&(bills.residual!=0)].itertuples():
   q=v[abs(v.sec-z.t)<.14]
   ent=ii[(abs(ii.t-z.t)<.14)&(ii.handle>0)]
   items.append(dict(match=m,t=z.t,residual=z.residual,near_purchase='|'.join(q['item'].fillna('?')),inventory='|'.join(ent['item']),status='purchase_candidate' if len(q)==1 and z.residual<0 else 'other'))
 for name,rows in [('neutral_extra',audit),('sample_checks',samples),('wallet_review',items)]:save(rows,name)
 print(pd.DataFrame(audit).groupby('compatible').gap.agg(['size','sum']))
 print(pd.DataFrame(samples).groupby(['source','n_near']).size())
 print(pd.DataFrame(items).status.value_counts())
if __name__=='__main__':residuals()
