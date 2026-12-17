from rescan_stats import *
from bisect import bisect_right
D=Path("pilot/laststep");D.mkdir(exist_ok=True)
def out(z,k):z.to_csv(D/(k+'.csv'),encoding='utf-8-sig',index=False,float_format='%.6f')
tr=pd.read_csv(O/'transitions.csv')
y=pd.read_csv(O/'approach.csv')
def extract(r):
 k=int(r['match']);s=int(r['slot']);side=s//5
 pos=herotrack(k);logs=gzip.open(f'local/micro/{k}.gz','rb').read().splitlines()
 ts=[float(l.split(b' ',1)[0]) for l in logs]
 def snap(t):
  z=np.fromstring(logs[bisect_right(ts,t)-1],sep=' ')
  return z[0],z[21:].reshape(-1,6)
 dead=defaultdict(list)
 for l in Path(f'local/deaths/{k}.txt').read_text().splitlines():
  u=l.split()
  if u[0]=='D':dead[float(u[1]),float(u[4]),float(u[5])].append(int(u[6]))
 kk=K[K.match==k]
 life=defaultdict(list)
 for l in Path(f'local/life/{k}.txt').read_text().splitlines():
  u=l.split()
  if u[-1]!='mud_golem_split':life[tuple(map(int,u[1:3]))].append((float(u[3]),float(u[4]) or 1e5))
 typ=defaultdict(list);casts=json.load(open(f'local/games/{k}.json','rb'))['players'][s]['stats']
 for l in Path(f'local/transition/{k}.txt').read_text().splitlines():
  u=l.split()
  if u[0]=='A' and int(u[2])==s and u[3]=='true' and u[4]=='false' and 'creep_' in u[5] and u[6].startswith('npc_dota_hero_'):typ[float(u[1])].append(u[5].split('_')[-1])
 seq=tr[tr.match==k];rows=[];paths=[]
 for z in y[y.match==k].itertuples(index=False):
  t=z.t;p=pos(t)[s];pre=pos(t-2)[s];camp=np.array([z.cx,z.cy])+.5;m=np.array([z.x,z.y])
  row=z._asdict();rows.append(row)
  def dist(w):return norm(w-camp)
  def trace(time):return dist(pos(time)[s])
  tic,u=snap(t-2);_,after=snap(t+.45)
  avail=np.array([v for v,iv in life.items() if any(i<=t-2<j for i,j in iv)])+.5
  nearest=avail[norm(avail-pre).argmin()]
  close=norm(pre-nearest)-norm(p-nearest)
  prev=seq[(seq.b==t)&(seq.kind=='LL')&seq.clean&(seq.gap<=6)]
  a0=kk[kk.t==t];ids=[i for w in a0.itertuples() for i in dead[round(t+w.lag,4),w.x,w.y]]
  foe=u[(u[:,1]!=side)&(norm(u[:,2:4]-m)<=9)]
  rest=after[(after[:,1]!=side)&(norm(after[:,2:4]-m)<=9)]
  end=foe[np.isin(foe[:,0],ids)]
  good=len(end)==len(ids)==len(a0) and len(ids)>0
  mv=np.stack([pos(t+i*.2)[s] for i in range(-10,1)])
  walk=norm(np.diff(mv,axis=0))
  ab=[i['ability'] for i in casts.get('abilityCastEvents') or [] if t-2.1<=i['time']<=t+.1]
  item=[i['item'] for i in casts.get('itemCastEvents') or [] if t-2.1<=i['time']<=t+.1]
  row.update(side=side,lane=a0.lane.iloc[0],role=a0.role_lane.iloc[0],ambiguous=int(a0.candidates.max()>1),single=int(len(a0)==1),kind_last=' '.join(typ[t]),ranged=int('ranged' in typ[t]),abilities=' '.join(ab),items=' '.join(item),in6=int(len(prev)>0),npre=len(foe),nleft=len(rest),clear=int(len(rest)==0),valid=int(good),hero_end=norm(p-m),hero_start=norm(pre-m),standing=dist(m)-dist(p),toward_death=dist(pre)-dist(m),travel=walk.sum(),jump=walk.max(),moved=norm(pre-p),close_pre=close,same_pre=float(norm(nearest-camp)<.1),endhalf=trace(t-.5)-dist(p),prevhalf=trace(t-2)-trace(t-.5),after2=dist(p)-trace(t+2),active=float(len(ab)>0),distpre=dist(pre),pre_tick=t-tic)
  if good:
   ep=end[:,2:4].mean(axis=0)
   row.update(tx=ep[0],ty=ep[1],relative=dist(pre)-dist(ep),creep_move=dist(ep)-dist(m),to_last=norm(pre-ep),last_hp=end[:,4].sum(),last_frac=end[:,4].sum()/end[:,5].sum())
   other=foe[~np.isin(foe[:,0],ids)]
   if len(other):
    row.update(order_adv=dist(other[:,2:4]).mean()-dist(ep),final_near=float(dist(ep)<=dist(other[:,2:4]).min()),hp_diff=row['last_frac']-np.mean(other[:,4]/other[:,5]))
  if len(prev):
   v=prev.iloc[-1];point=np.array([v.x,v.y]);h=pos(v.t)[s]
   row.update(prev_t=v.t,prev_x=v.x,prev_y=v.y,prev_gap=v.gap,prev_to_final=dist(point)-dist(m),hero_adv=dist(h)-dist(p),prev_stand=dist(point)-dist(h))
  for i in range(-20,21):
   time=t+i*.2;h=pos(time)[s]
   if h.min()<0 or time>z.b:continue
   if i<=0:
    _,w=snap(time);obj=w[(w[:,1]!=side)&np.isin(w[:,0],ids)]
   else:obj=[]
   rec=dict(match=k,t=t,dt=i*.2,group=z.group,hero=z.hero,hx=h[0],hy=h[1],remain=dist(h)-dist(p),to_end=norm(h-m))
   if len(obj):rec.update(tx=obj[:,2].mean(),ty=obj[:,3].mean(),hp=obj[:,4].sum())
   paths.append(rec)
 return rows,paths
if __name__=='__main__':
 rows=[];paths=[]
 for r in games:
  d,p=extract(r);rows+=d;paths+=p
 z=pd.DataFrame(rows);out(z,'events');out(pd.DataFrame(paths),'trajectory')
 assert len(z)==283 and abs(z.before-z.toward_death-z.standing).max()<.0001
 print(z.groupby('group')[['valid','single','in6','clear','ambiguous']].sum())
 print(z.groupby(['group','match']).mean(numeric_only=True).groupby('group').mean().loc[order].T.iloc[41:].round(2).to_string())
