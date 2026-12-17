from entry import *
def decisions(r,ref):
 k=int(r['match']);s=int(r['slot']);side=s//5
 h=json.load(open(f'local/games/{k}.json','rb'))
 dmg={int(x['t']) for x in pvp(h) if s in [x['a'],x['v']]}
 cr=gzip.open(f'local/creeps/{k}.gz','rt').read().splitlines()
 lives=defaultdict(list)
 for row in Path(f'local/life/{k}.txt').read_text().splitlines():
  a=row.split();start=float(a[3]);end=float(a[4]) or 1e5
  if len(a)>5 and a[-1]=='mud_golem_split':continue
  lives[a[1]+':'+a[2]].append((start,end))
 frames=[];ill=set();neutral=[]
 for line in Path(f'local/transition/{k}.txt').read_text().splitlines():
  a=line.split()
  if a[0]=='P':frames.append(np.array(a[1:],float));continue
  if int(a[2])!=s:continue
  t=float(a[1])
  if a[4]=='true' or not a[6].startswith('npc_dota_hero_'):
   if a[3]=='true':ill.add(t)
  elif a[3]=='false' and int(a[7])>0 and 'neutral_' in a[5]:neutral.append(t)
 f=np.array(frames);ts=f[:,0];xy=f[:,1:].reshape(-1,10,2)
 def pos(t):return xy[ts.searchsorted(t,side='right')-1]
 neutral=np.array(sorted(set(neutral)))
 last=-100
 for v in K[K.match==k].sort_values('t').itertuples():
  # use first full second after the last hit; all predictors available then
  q=math.floor(v.t)+1
  if q<62 or q+20>=len(cr) or q-last<10 or v.t in ill or norm(pos(v.t)[s]-[v.x,v.y])>10:continue
  players=pos(q);pt=players[s];ix=neutral.searchsorted(q,side='right')
  if pt.min()<0 or (ix and q-neutral[ix-1]<6):continue
  idx=lanes.index(v.lane)
  e=decode(cr[q]);e=e[e[:,1]==idx]
  u=e[e[:,2]!=side];a=e[e[:,2]==side]
  if len(u) and min(norm(u[:,3:]-[v.x,v.y]))<=8:continue
  options=[]
  for j in np.argsort(norm(camps+.5-pt)):
   c=camps[j]+.5;dist=norm(pt-c)
   if dist>30:break
   key=':'.join(map(str,camps[j]))
   mobs=sum(start<=q<end for start,end in lives[key])
   if mobs:options.append((key,dist,mobs))
  if not options:continue
  last=q
  key,dist,mobs=options[0]
  gate=ref[key];g=np.array([gate.gx,gate.gy])
  row=dict(match=k,hero=r['hero'],group=r['group'],sec=q,time=clock(q),lane=v.lane,minute=q/60,side=side,camp=key,dist=dist,mobs=mobs,options=len(options),x=pt[0],y=pt[1],lx=v.x,ly=v.y,gx=g[0],gy=g[1],same_lane=int(v.lane==gate.lane),nw=h['players'][s]['stats']['networthPerMinute'][q//60],prior5=int(any(i in dmg for i in range(q-4,q+1))))
  op=players[(np.arange(10)//5!=side)&(players[:,0]>0)]
  mates=players[(np.arange(10)//5==side)&(np.arange(10)!=s)&(players[:,0]>0)]
  row.update(opp=min(norm(op-pt),default=200),mate=min(norm(mates-pt),default=200))
  if len(u):
   b=u[norm(u[:,3:]-[v.x,v.y]).argmin()]
   old=decode(cr[q-3]);old=old[(old[:,0]==b[0])&(old[:,1]==idx)&(old[:,2]!=side)]
   z=norm(b[3:]-[v.x,v.y])
   row.update(near=z,ex=b[3],ey=b[4],gate_d=min(norm(u[:,3:]-g)),closing=norm(old[0,3:]-[v.x,v.y])-z if len(old) else np.nan,al_count=sum(norm(a[:,3:]-b[3:])<=8),en_count=sum(norm(u[:,3:]-b[3:])<=8))
  hit=neutral[ix] if ix<len(neutral) else np.inf
  if hit-q<=20:
   y=pos(hit-.00001)[s];j=norm(camps+.5-y).argmin()
   if norm(camps[j]+.5-y)<=6:
    row['choice']=':'.join(map(str,camps[j]));row['delay']=hit-q
  for w in [8,12,16,20]:
   row['start'+str(w)]=int(row.get('delay',100)<=w)
   row['live'+str(w)]=int(row['start'+str(w)] and row.get('choice') in [i[0] for i in options])
   row['nearest'+str(w)]=int(row['start'+str(w)] and row.get('choice')==key)
  yield row
if __name__=='__main__':
 ref={x.camp:x for x in pd.read_csv(F/'entry.csv').drop_duplicates('camp').itertuples()}
 b=pd.DataFrame([i for r in games for i in decisions(r,ref)])
 export(b,'choice')
 print(b.groupby('group').agg(n=('sec','size'),near=('near','count'),camp=('dist','mean'),start=('start12','mean'),live=('live12','mean'),first=('nearest12','mean'),same=('same_lane','mean')))
 print(b.groupby(['group',pd.cut(b.near,[0,20,40,60,200])],observed=True).live12.agg(['size','mean']).round(3))

