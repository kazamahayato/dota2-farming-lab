from explore import *
import gzip,bisect,math,concurrent.futures as cf
from collections import defaultdict
O=P/'micro';O.mkdir(exist_ok=True)
K=pd.read_csv(P/'towers/kills.csv')
Z=pd.read_csv(P/'discovery/mid_checks.csv').set_index('match')
def extract(r):
 k=r.match;s=r.slot;side=s//5;file=Path(f'local/micro/{k}.gz')
 if not file.exists():return []
 m_net=json.load(open(f'local/games/{k}.json','rb'))['players'][s]['stats']['networthPerMinute']
 times=Counter();dead=defaultdict(list)
 for line in Path(f'local/deaths/{k}.txt').read_text().splitlines():
  v=line.split()
  if v[0]=='K' and int(v[2])==s and ('goodguys' in v[3])==bool(side) and 0<=float(v[1])<1200:times[float(v[1])]+=1
  if v[0]=='D':dead[round(float(v[1]),4),float(v[4]),float(v[5])].append(int(v[6]))
 hit={}
 for t,z in K[(K.match==k)&(K.t<1200)].groupby('t'):
  if len(z)!=times[t]:continue
  pos=z[['x','y']].values
  if np.ptp(pos,axis=0).max()>8:continue
  ids=[i for w in z.itertuples() for i in dead[round(t+w.lag,4),w.x,w.y]]
  if len(set(ids))!=len(z):continue
  hit[t]=(pos.mean(0),ids,z.iloc[0],int(z.candidates.max()))
 lines=gzip.open(file,'rb').read().splitlines();ts=[float(line.split(b' ',1)[0]) for line in lines]
 assert np.all(np.diff(ts)>0)
 def snap(t):
  a=np.fromstring(lines[bisect.bisect_right(ts,t)-1],sep=' ')
  return a[0],a[1:21].reshape(10,2),a[21:].reshape(-1,6)
 def valid(p):return (p>0).all(axis=-1)
 def dist(x,y):return np.linalg.norm(x-y,axis=-1)
 def close(p,y):
  a=p[valid(p)]
  return dist(a,y).min() if len(a) else 200.
 result=[]
 for t,u in zip(sorted(times),sorted(times)[1:]):
  if t//600!=u//600:continue
  row=dict(match=k,hero=r.hero,group=r.group,person=int(Z.loc[k,'person']),rank=G.index(r.group),t=t,next=u,dt=u-t,quick=int(u-t<=1.001),multi=times[t],period=int(t//600),income10=Z.loc[k,'income10'])
  result.append(row)
  if t not in hit:continue
  pt,ids,z,cand=hit[t]
  row.update(x=pt[0],y=pt[1],lane=z.role_lane,axis=z.progress,own_dist=z.own_dist,opp_dist=z.opp_dist,both=int(z.own_live*z.opp_live),candidates=cand)
  if u in hit:
   row.update(kill_gap=dist(pt,hit[u][0]),next_x=hit[u][0][0],next_y=hit[u][0][1],same_lane=int(z.lane==hit[u][2].lane))
  now,h,c=snap(t-.10);me=h[s]
  if not valid(me) or t-now>.4:continue
  tar=c[np.isin(c[:,0],ids)]
  if len(tar)!=len(ids) or (tar[:,1]==side).any() or dist(tar[:,2:4].mean(0),pt)>4:continue
  allies=c[c[:,1]==side];rest=c[(c[:,1]!=side)&~np.isin(c[:,0],ids)]
  ally=h[[i for i in range(10) if i//5==side and i!=s]]
  foe=h[5*(1-side):5*(1-side)+5]
  ds=dist(rest[:,2:4],pt);mask=ds<=6
  row.update(hx=me[0],hy=me[1],lag=t-now,hero_dist=dist(me,pt),mate=close(ally,pt),foe=close(foe,pt),ally_n=sum(dist(allies[:,2:4],pt)<=6),enemy_n=mask.sum(),enemy3=sum(ds<=3),enemy9=sum(ds<=9),enemy_hero6=sum(dist(rest[:,2:4],me)<=6),nearest=min(ds,default=200.),low=sum(rest[mask,4]<=rest[mask,5]*.5),minhp=min(rest[mask,4],default=np.nan),target_hp=tar[:,4].mean())
  other=rest[mask];ls=other[other[:,4]<=other[:,5]*.5]
  for rad in (3,9):
   pack=rest[ds<=rad];row[f'low{rad}']=sum(pack[:,4]<=pack[:,5]*.5)
  if len(ls):
   row['low_to_hero']=dist(ls[:,2:4],me).min()
   row['low_to_hit']=dist(ls[:,2:4],pt).min()
   row['low_ratio']=min(ls[:,4]/ls[:,5])
   # One fixed comparator: the other creep with lowest remaining HP fraction.
   best=ls[np.lexsort((ls[:,0],ls[:,4]/ls[:,5]))[0]]
   row.update(bx=best[2],by=best[3],bidx=best[0],b_hp=best[4],bmax=best[5])
   for key in ['0','1','2']:
    tm,hs,cs=snap(t-{'0':.10,'1':1.,'2':2.}[key])
    first=cs[np.isin(cs[:,0],ids)];second=cs[cs[:,0]==best[0]]
    if len(first)==len(ids) and len(second) and valid(hs[s]):
     aa=first[:,2:4].mean(0);bb=second[0,2:4];pp=hs[s]
     da=dist(aa,pp);db=dist(bb,pp);ab=dist(aa,bb)
     row['da'+key]=da;row['db'+key]=db;row['ab'+key]=ab
     row['blood'+key]=second[0,4]/second[0,5]
     if ab>.05:
      row['along'+key]=np.dot(pp-aa,(bb-aa)/ab)
      row['cross'+key]=abs((pp[0]-aa[0])*(bb[1]-aa[1])-(pp[1]-aa[1])*(bb[0]-aa[0]))/ab
   row['next_is_b']=int(best[0] in hit[u][1]) if u in hit and u-t<=1.001 else np.nan
  for cutoff in [.25,.75]:row[f'low{int(cutoff*100)}']=sum(other[:,4]<=other[:,5]*cutoff)
  if len(other):
   row['rest_to_hero']=dist(other[:,2:4],me).min()
  _,h0,c0=snap(t-2.0)
  for delay in (1,2):
   _,early,cp=snap(t-delay)
   mob=cp[(cp[:,1]!=side)&~np.isin(cp[:,0],ids)&(dist(cp[:,2:4],pt)<=6)]
   row[f'low_before{delay}']=sum(mob[:,4]<=mob[:,5]*.5)
   row[f'n_before{delay}']=len(mob)
  row['gold_hero']=m_net[int(t//60)] if len(m_net)>int(t//60) else np.nan
  if valid(h0[s]):row.update(approach=dist(h0[s],pt)-dist(me,pt),before_n=sum((c0[:,1]!=side)&(dist(c0[:,2:4],pt)<=6)))
  _,h1,_=snap(u-.10)
  if valid(h1[s]):row.update(hero_gap=dist(me,h1[s]))
 return result
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as pool:x=pd.DataFrame([v for a in pool.map(extract,M.itertuples()) for v in a])
 print(x.groupby('period')[['match','x','hero_dist','kill_gap']].count(),x.match.nunique())
 print(x.groupby(['period','quick'])[['kill_gap','hero_gap','hero_dist','enemy_n','ally_n','nearest','low','mate','foe','approach']].median().round(2).to_string())
 x.to_csv(O/'pairs.csv',index=False,encoding='utf-8-sig')

