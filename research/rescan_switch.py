from rescan_stats import *
from scipy.stats import spearmanr
def sequence(r):
 k=int(r['match']);s=int(r['slot']);v=a[(a.match==k)].reset_index(drop=True)
 pos=herotrack(k)
 events=[];loc=defaultdict(list);hit=[[],[]]
 for l in Path(f'local/transition/{k}.txt').read_text().splitlines():
  if not l.startswith('A '):continue
  u=l.split();t=float(u[1]);j=int('neutral_' in u[5])
  if int(u[2])!=s or (not j and ('goodguys' in u[5])!=(s>=5)) or u[4]=='true' or not u[6].startswith('npc_dota_hero_'):continue
  if u[3]=='true':events.append((t,j))
  elif int(u[7])>0:hit[j].append(t)
 for l in Path(f'local/waves/{k}.txt').read_text().splitlines():
  u=l.split()
  if u[0]=='W' and int(u[2])==s:loc[float(u[1]),1].append(np.array(u[6:8],float)+.5)
 for u in K[K.match==k].itertuples():loc[u.t,0].append(np.array([u.x,u.y]))
 times=sorted(set(events));data=[]
 for lo,hi in [(300,600),(600,1200),(1200,1500)]:
  w=[(t,j) for t,j in times if lo<=t<hi]
  for i,((t,j),(b,h)) in enumerate(zip(w,w[1:])):
   m=v.iloc[int(t):int(b)+1];z=pos(t)[s];p=pos(b)[s]
   def point(t,j):
    xy=loc[t,j]
    return np.mean(xy,axis=0) if len(xy) else np.full(2,np.nan)
   x=point(t,j);y=point(b,h)
   clean=(norm(x-z)<=10 and norm(y-p)<=10 and m.alive.all() and b>t and (len(w)<=i+2 or w[i+2][0]!=b) and (i==0 or w[i-1][0]!=t))
   hits=[t1 for t1 in hit[h] if t<t1<=b+.001]
   near0=v.iloc[int(t)]
   data.append(dict(match=k,hero=r['hero'],group=r['group'],code=order.index(r['group']),start=lo,t=t,b=b,gap=b-t,kind='LJ'[j]+'LJ'[h],switch=j!=h,first_to_hit=min(hits)-t if hits else np.nan,hit_to_kill=b-min(hits) if hits else np.nan,x=x[0],y=x[1],nx=y[0],ny=y[1],direct=norm(x-y),walk=norm(z-p),path=m.move.iloc[:-1].sum(),camp=near0.wild,lane=near0.lane,mate=near0.mate,foe=near0.foe,pvp=m.pvp.max(),clean=clean))
 return data
def analyze(x):
 src=pd.read_csv(O/'per_game.csv');results=[]
 for (k,lo),v in x.groupby(['match','start']):
  q=src[(src.match==k)&(src.start==lo)].iloc[0]
  n=q.alive*({300:5,600:10,1200:5}[lo])
  s=v[v.switch];w=s[s.clean];f=w[w.gap<=15]
  p=dict(q)
  for t in [8,10,12,15,20,25,30]:
   p['all'+str(t)]=(s.gap<=t).sum()/n
   p['verified'+str(t)]=(w.gap<=t).sum()/n
  p.update(switches=len(s),edges=len(v),fraction=len(s)/len(v),quick_fraction=len(f)/len(w) if len(w) else np.nan,rate=len(f)/len(v),real_time=len(f)/({300:5,600:10,1200:5}[lo]),count=len(f),l2j=(f.kind=='LJ').sum()/n,j2l=(f.kind=='JL').sum()/n,quiet=f.pvp.eq(0).sum()/n,quiet_rate=(w.pvp==0).sum()/n,dist=w.direct.median(),time=w.gap.median(),shortpath=(f.direct<=25).sum()/n,farpath=(f.direct>25).sum()/n,quick_time=f.gap.median(),solo=(f.mate>16).sum()/n,together=(f.mate<=16).sum()/n)
  results.append(p)
 q=pd.DataFrame(results);save(q,'transition_game')
 d=q[q.start==600].copy()
 cols='switch15 all15 verified15 l2j j2l quiet solo together dist time shortpath farpath count switches fraction quick_fraction rate quick_time real_rate'.split()
 print(d.groupby('group')[cols].median().loc[order].round(3).T.to_string())
 print(d.groupby(['hero','group'])[['verified15','l2j','j2l','fraction','rate','quick_fraction']].median().round(3).to_string())
 print(x[(x.start==600)&x.switch].groupby(['group','kind']).agg(n=('gap','size'),cl=('clean','sum'),median=('gap','median'),dist=('direct','median'),move=('walk','median'),first=('first_to_hit','median'),kill=('hit_to_kill','median')).round(2).to_string())
if __name__=='__main__':
 x=pd.DataFrame([item for r in games for item in sequence(r)])
 save(x,'transitions');analyze(x)
