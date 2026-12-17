"""Second-pass exposure flags. A? and B? are candidates, not a no-confounding guarantee."""
from storage import *
from scipy.spatial import cKDTree
roads=pd.read_csv(ROOT/'pilot/entry/roads.csv')
lanes=['top','mid','bot']
road=[cKDTree(roads[roads.lane==k][['x','y']].values) for k in lanes]
camps=pd.read_csv(ROOT/'camps.csv')[['x','y']].values
def micro(m):
 data=np.array([x.split(None,21)[:21] for x in gzip.open(ROOT/f'local/micro/{m}.gz','rb')],float)
 return data[:,0],data[:,1:].reshape(-1,10,2)
def prepare(m,slot,att):
 ts,p=micro(m)
 g=game(m)
 kills=[]
 for x in (ROOT/f'local/waves/{m}.txt').read_text().splitlines():
  if x.startswith('W '):
   w=x.split();kills.append((float(w[1]),int(w[2]),(int(w[4]),int(w[5]))))
 others=att[(att.match==m)&(att.slot!=slot)].copy()
 missing=others.lane.isna()
 if missing.any():
  v=others[missing]
  xy=p[np.clip(np.searchsorted(ts,v.t),0,len(p)-1),v.slot.astype(int)]
  ds=np.array([r.query(xy)[0] for r in road]).T
  others.loc[missing,'lane']=np.where(ds.min(axis=1)<12,ds.argmin(axis=1),-1)
 def screen(a,b,case):
  mask=(ts>=a)&(ts<b)
  hero=p[mask,slot];allies=np.delete(p[mask],slot,axis=1)
  dist=np.linalg.norm(allies-hero[:,None],axis=2)
  near=dist.min()
  lane=0 if case else np.argmin([np.median(r.query(hero)[0]) for r in road])
  # Fixed case camps, otherwise evaluate a local resource corridor near the observed path.
  zone={(90,158),(96,164)} if case else set(map(tuple,camps[cKDTree(hero).query(camps+.5)[0]<12]))
  flags=[]
  if (hero<=0).any() or np.diff(np.r_[a,ts[mask],b]).max()>.4:flags.append('track')
  if near<=16:flags.append('peer')
  if any(a-1<=x['t']<b and ((x['v']==slot and x['a']>=0 and x['a']!=slot) or (x['a']==slot and x['v']>=0 and x['v']!=slot)) for x in g.get('damageSeconds',[]) or []):flags.append('pvp')
  if any(a-1<=x['t']<b and x['dst']==slot and x['src']>=0 and x['src']!=slot for x in g.get('healSeconds',[]) or []):flags.append('heal')
  if any(a-4<=x['t']<b and x['p']==slot and x.get('a',-1)>=0 and x.get('a')!=slot for x in g.get('controlEvents',[]) or []):flags.append('control')
  if any(a-30<=t<b and s!=slot and pt in zone for t,s,pt in kills):flags.append('camp_kill')
  if any(a-30<=x['time']<b and (x['campX'],x['campY']) in zone and x.get('player')!=slot for x in g.get('spawnBlocks',[]) or []):flags.append('block')
  warm=np.delete(p[(ts>=a-30)&(ts<b)],slot,axis=1).reshape(-1,2)
  if zone and (cKDTree(warm).query(np.array(list(zone))+.5)[0]<5).any():flags.append('camp_visit')
  v=others[(others.t>=a-30)&(others.t<b)]
  l=v[v.lane==lane]
  enemy=l[(l.slot<5)!=(slot<5)]
  if (v.lane<0).any():flags.append('unlocated_hit')
  if not zone:flags.append('no_camp')
  label='C' if flags else ('B?' if len(l) else 'A?')
  return dict(match=m,slot=slot,start=a,end=b,width=round(b-a),case=case,lane=lanes[lane],min_peer=near,camps='|'.join('%d,%d'%pt for pt in sorted(zone)),lane_other=len(l),lane_enemy=len(enemy),missing_lane=(v.lane<0).sum(),pool=label,flags='|'.join(flags))
 return screen
if __name__=='__main__':
 cand=pd.read_csv(HERE/'candidates.csv')
 att=pd.read_csv(ROOT/'pilot/health/attacks.csv')
 rows=[]
 for r in pd.read_csv(HERE/'manifest.csv').itertuples():
  m=r.match;s=prepare(m,r.slot,att)
  for w in cand[cand.match==m].itertuples():rows.append(s(w.start,w.end,False))
  if m in [9143741984,9143742535]:
   a=610.23 if m==9143741984 else 611.07
   for width in [30,60,120]:rows.append(s(a,a+width,True))
 df=pd.DataFrame(rows).merge(pd.read_csv(HERE/'manifest.csv')[['match','hero','group','fold']])
 save(df,'screened')
 print(df[~df.case].groupby(['width','pool']).size())
 print(df[df.case|((df.hero=='敌法师')&(df.width==60))][['match','start','width','min_peer','lane_enemy','pool','flags']].to_string(index=False))
 print(df['flags'].str.split('|').explode().value_counts())
