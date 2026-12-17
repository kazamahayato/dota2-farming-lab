"""Audit raw gold changes against combat events and item handles. Never impute a price."""
from storage import *
def audit(r):
 m=r.match;slot=r.slot
 if not (CACHE/str(m)/'ok').exists():store(m)
 e=read(m,'E');h=read(m,'H');c=read(m,'C');items=read(m,'I')
 assert set(h.pid)==set(c.pid)==set(e.pid),m
 g=pd.read_csv(ROOT/f'local/games/{m}.csv')
 g=g[(g.slot==slot)&(g.t<=1200)&(g.t>=0)]
 e['wallet']=e.reliable+e.unreliable
 d=e.set_index('t').diff().fillna(0).astype(int)
 d['residual']=d.wallet-d.earned+d.spent+d.death_loss+d.buyback
 note=d[(d.index<=1200)&((d.residual!=0)|(d.spent!=0)|(d.wallet<0))][['wallet','earned','spent','death_loss','buyback','residual']].copy()
 note['match']=m
 totals=dict(match=m,hero=r.hero,group=r.group,slot=slot,directory=r.directory,hero_n=len(h),courier_n=len(c),eco_n=len(e),unexplained=(note.residual!=0).sum(),gross_abs=note.residual.abs().sum(),t_backsteps=(h.t.diff()<0).sum())
 events=[]
 for reason,key in [(13,'lane'),(14,'neutral')]:
  delta=d[key][(d[key]>0)&(d.index<=1200.25)]
  bucket={t:[] for t in delta.index}
  for a in g[g.reason==reason].itertuples():
   i=np.abs(delta.index-a.t-.0667).argmin() if len(delta) else -1
   t=delta.index[i] if i>=0 else -10
   if .025<=t-a.t<=.11:
    # Tied timestamps can map to adjacent updates. Prefer the earliest bucket with capacity.
    times=delta.index[(delta.index-a.t>=.025)&(delta.index-a.t<=.11)]
    t=next((q for q in times if delta[q]-sum(v for _,v in bucket[q])>=a.gold),t)
    bucket[t].append((a.t,a.gold))
   else:events.append(dict(match=m,source=key,combat_t=a.t,combat_gold=a.gold,diff=-a.gold,n=1))
  for t,amt in delta.items():
   b=bucket[t]
   if not b and t>1200:continue
   gold=sum(x[1] for x in b)
   events.append(dict(match=m,source=key,t=t,combat_t=b[0][0] if b else None,lag=t-b[0][0] if b else None,combat_gold=gold,n=len(b),server_gold=amt,diff=amt-gold))
  totals[key+'_gold']=g.loc[g.reason==reason,'gold'].sum()
  totals[key+'_gap']=int(e[e.t<=1200].iloc[-1][key]-totals[key+'_gold'])
 trips=[]
 for handle,q in items[items.handle!=0].groupby('handle'):
  q=q.sort_values('tick');a=q.iloc[0]
  if a.t<1 or a.t>1200:continue
  def first(mask):
   b=q[mask];return b.t.iloc[0] if len(b) else np.nan
  stash=first((q.container=='H')&q.slot.between(9,14));load=first(q.container=='C')
  main=first((q.container=='H')&(q.slot<6))
  held=first((q.container=='H')&(q.slot<9))
  hit=note[np.abs(note.index-a.t)<=.12]
  near=items[(abs(items.t-a.t)<=.12)&(items.handle!=0)].handle.nunique()
  debit=int(-hit.wallet.iloc[0]+hit.earned.iloc[0]) if len(hit)==1 and near==1 and hit.wallet.iloc[0]<0 and not hit.death_loss.iloc[0] else None
  def value(t,dt):
   if pd.isna(t):return None
   v=h[h.t<=t+dt].tail(1)
   if len(v) and abs(v.t.iloc[0]-t-dt)<.35:return v.bonus.iloc[0]
  trips.append(dict(match=m,item=q[q.item!='?']['item'].iloc[0] if (q.item!='?').any() else '?',handle=handle,first=a.t,isolated_debit=debit,stash=stash,courier=load,held=held,main=main,load_to_held=held-load if held>=load else None,bonus_before=value(main,-.01),bonus_after=value(main,.4)))
 u=read(m,'U')
 u=u[(u.dmg_min>0)&(u.t<=1200)].copy()
 u['directory']=r.directory;u['match']=m
 return totals,note.reset_index(),trips,events,u
if __name__=='__main__':
 df=pd.read_csv(HERE/'manifest.csv')
 packets=[audit(r) for r in df.itertuples() if (CACHE/f'{r.match}.gz').exists()]
 a,b,c,d,u=zip(*packets)
 a=pd.DataFrame(a);save(a,'audit');save(pd.concat(b),'wallet_changes')
 c=pd.DataFrame(sum(c,[]));save(c,'deliveries')
 d=pd.DataFrame(sum(d,[]));save(d,'gold_batches')
 u=pd.concat(u);keys='directory kind name team maxhp base_ms range dmg_min dmg_max bat gold_min gold_max xp extra_xp armor'.split()
 table=u.groupby(keys,dropna=False).agg(first_match=('match','first'),first_t=('t','first'),games=('match','nunique'),records=('t','size')).reset_index()
 save(table,'observed_units')
 print(len(a),a[['hero_n','courier_n','eco_n','t_backsteps','unexplained','lane_gap','neutral_gap']].sum().to_dict())
 print(a[(a.lane_gap!=0)|(a.neutral_gap!=0)][['match','lane_gap','neutral_gap']])
 print(d.groupby(['source',d['diff']==0]).agg(batch=('match','size'),events=('n','sum'),diff=('diff','sum')))
 print(c.load_to_held.describe(),len(table))
 print(c[(c.match==9143741984)&c['first'].between(550,720)].to_string(index=False))

