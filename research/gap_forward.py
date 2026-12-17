from gapcheck import *
def measure(k,b):
 s=int(next(x for x in games if int(x['match'])==k)['slot'])
 m=json.load(open(f'local/games/{k}.json','rb'))
 contact={int(x['t']) for x in pvp(m) if s in (x['a'],x['v'])}
 frames=[];ill=set();hits=[]
 for l in Path(f'local/transition/{k}.txt').read_text().splitlines():
  a=l.split()
  if a[0]=='P':frames.append([float(a[1]),float(a[2+s*2]),float(a[3+s*2])]);continue
  if int(a[2])!=s:continue
  if a[4]=='true' or not a[6].startswith('npc_dota_hero_'):
   if a[3]=='true':ill.add(float(a[1]))
  elif a[3]=='false' and 'neutral_' not in a[5] and ('goodguys' in a[5])==(s>=5) and int(a[7])>0:hits.append(float(a[1]))
 f=np.array(frames);ts=f[:,0];xy=f[:,1:]
 def pos(t):return xy[ts.searchsorted(t,side='right')-1]
 creeps=gzip.open(f'local/creeps/{k}.gz','rt').read().splitlines()
 units=defaultdict(list)
 for l in Path(f'local/waves/{k}.txt').read_text().splitlines():
  a=l.split()
  if a[0]=='W' and int(a[2])==s:units[float(a[1])].append(np.array(a[6:8],float)+.5)
 lane=K[K.match==k]
 for v in lane.itertuples():units[v.t].append(np.array([v.x,v.y]))
 def local(t):return t not in ill and len(units[t])>0 and max(norm(pos(t)-units[t]))<=10
 cs=sorted(t for t in set(lane.t) if local(t))
 cash=defaultdict(int)
 for w in rows(f'local/games/{k}.csv'):
  if int(w['slot'])==s and int(w['reason']) in (13,14) and int(w['gold'])>0:cash[float(w['t']),int(w['reason'])]+=int(w['gold'])
 run=[list(g.itertuples()) for _,g in b.groupby('run')]
 for j,ev in enumerate(run):
  a=ev[0]
  if j==0 or a.kind!='J' or run[j-1][-1].tie or a.tie or pd.isna(a.spawn):continue
  ix=next((i for i,u in enumerate(ev) if (u.camp,u.spawn)!=(a.camp,a.spawn)),len(ev))
  after=run[j+1][0].t if j+1<len(run) else np.inf
  for mode,t in [('first',a.t),('exit',ev[ix-1].t)]:
   if t+30>len(creeps) or not local(t) or (mode=='exit' and (ev[ix-1].tie or (ix<len(ev) and ev[ix].t==t))):continue
   p=pos(t)
   u=np.fromstring(creeps[int(t)],sep=' ')[1:].reshape(-1,5)
   enemy=u[u[:,2]!=s//5,3:]+.5
   ds=norm(enemy-p)
   r=dict(match=k,group=a.group,hero=a.hero,cycle=f'{k}-{j}',mode=mode,t=t,time=clock(t),x=p[0],y=p[1],camp=a.camp,dist=ds.min() if len(ds) else np.nan,n25=sum(ds<=25),prev5=int(any(i in contact for i in range(int(t)-5,int(t)))),minute=t/60,first_j=a.t,from_lane=t-run[j-1][-1].t)
   if len(ds):
    q=enemy[ds.argmin()];r.update(cx=q[0],cy=q[1])
    for sec in [2,4]:
     steps=xy[(ts>t)&(ts<=t+sec)]
     if not len(steps) or steps.min()<0:continue
     dl=norm(np.diff(np.vstack([p,steps]),axis=0))
     gain=r['dist']-norm(steps[-1]-q)
     r['gain'+str(sec)]=gain;r['path'+str(sec)]=dl.sum()
     r['jump'+str(sec)]=int(dl.max()>3)
     r['eff'+str(sec)]=gain/max(dl.sum(),.01)
   ret=min((i-t for i in cs if i>t),default=np.inf)
   hit=min((i-t for i in hits if i>t),default=np.inf)
   for sec in (10,15,20,30):
    r[f'local{sec}']=int(ret<=sec)
    r[f'hit{sec}']=int(hit<=sec)
    r[f'credit{sec}']=int(after-t<=sec)
   r['second30']=int(any(u.camp!=a.camp and pd.notna(u.camp) and u.t<=t+30 for u in ev))
   r['lane_gold']=sum(v for (i,c),v in cash.items() if t+.001<i<=t+30.001 and c==13)
   r['j_gold']=sum(v for (i,c),v in cash.items() if t+.001<i<=t+30.001 and c==14)
   r['total']=r['lane_gold']+r['j_gold']
   yield r
if __name__=='__main__':
 a=pd.read_csv(Q/'events.csv')
 x=pd.DataFrame([w for k,b in a.groupby('match') for w in measure(k,b)])
 write(x,'forward')
 print(x.groupby(['mode','group']).size())
 print(x.groupby(['mode','group'])[['dist','n25','prev5','local15','local30','hit15','credit15','second30','total']].mean().round(3).to_string())
