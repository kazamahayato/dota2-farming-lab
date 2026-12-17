from laststep import *
f=pd.read_csv(D/'detail.csv')
a=pd.read_csv(H/'attacks.csv').query('own==1 and direct==1').sort_values('t')
rows=[]
for r in games:
 k=int(r['match']);s=int(r['slot']);side=s//5;pos=herotrack(k)
 logs=gzip.open(f'local/micro/{k}.gz','rb').read().splitlines()
 ts=[float(l.split(b' ',1)[0]) for l in logs]
 def snap(t):
  z=np.fromstring(logs[bisect_right(ts,t)-1],sep=' ')
  return z[21:].reshape(-1,6)
 dead=defaultdict(list)
 for l in Path(f'local/deaths/{k}.txt').read_text().splitlines():
  u=l.split()
  if u[0]=='D':dead[int(u[6])].append((float(u[1]),u[7]=='true'))
 log=a[a.match==k]
 for v in f[f.match==k].itertuples(index=False):
  t=v.t;end=t+v.first_to_hit;m=np.array([v.x,v.y])
  w=log[(log.t>=t-24)&(log.t<end)]
  hits=[i for i in w.itertuples() if norm(pos(i.t)[s]-m)<=10]
  den=[i for i in hits if i.t>t+.1 and i.friend==1 and i.left==0 and norm(pos(i.t)[s]-m)<=9]
  before=[i for i in hits if i.friend==0 and i.t<=t+.001]
  start=t
  for i in reversed(before):
   if start-i.t>4:break
   start=i.t
  def units(t,side1,radius=9):
   z=snap(t);return z[(z[:,1]==side1)&(norm(z[:,2:4]-m)<=radius)]
  initial=units(start-.1,1-side)
  last=units(t-.12,1-side)
  ally=units(t-.12,side)
  def mortality(units0,beg):
   return [next(((dt,siege) for dt,siege in dead[int(i)] if beg-.001<=dt<beg+45),(np.nan,False)) for i in units0[:,0]]
  old=mortality(initial,start-.4);fin=mortality(last,t-.4)
  death=max([dt for dt,_ in fin],default=np.nan) if all(np.isfinite(dt) for dt,_ in fin) else np.nan
  wave=max([dt for dt,_ in old],default=np.nan) if all(np.isfinite(dt) for dt,_ in old) else np.nan
  d=min([i.t for i in den],default=np.nan)
  elapsed=np.arange(0,min(10,v.first_to_hit),.2)
  pp=np.array([pos(t+dt)[s] for dt in elapsed])
  dist=norm(pp-m)
  exit6=next((dt for dt,ds in zip(elapsed,dist) if ds>6),np.nan)
  n=units(t+.45,1-side)
  rows.append(dict(match=k,t=t,group=v.group,hero=v.hero,side=side,start=start,initial=len(initial),hp=initial[:,4].sum(),siege=any(g for x,g in old),duration=t-start,wave=wave-start,deadlag=death-t,last_n=len(last),left=len(n),ally=len(ally),low=sum(ally[:,4]<=ally[:,5]*.5),kills=sum((i.t>=start and i.left==0) for i in before),hit=v.first_to_hit,stay=v.stay6,exit6=exit6,continued=v.continued,denied=v.denied,deny=d-t,deny_type=den[0].target.split('_')[-1] if den else '',still=len(units(d-.12,1-side)) if den else np.nan,early=int(np.isfinite(exit6) and exit6<=3),rad=norm(pos(t)[s]-m),before=v.before,valid=int(len(before)>0 and abs(before[-1].t-t)<.01),hit_net=v.hit_net))
z=pd.DataFrame(rows)
out(z,'cleanup')
assert z.deny.notna().sum()==z.denied.sum()
print(z[z.denied==1][['match','t','hero','group','deny','deny_type','still','left','deadlag','stay','exit6','hit']].round(2).to_string(index=False))
print(z.groupby('group').agg(n=('t','size'),valid=('valid','sum'),near=('early','sum'),ally=('ally','median'),low=('low',lambda x:(x>0).sum()),exit6=('exit6','median')))
print(z.groupby(['group',z.denied])[['hit','stay','exit6','deny','duration']].median().round(2))
print(z.groupby('group').apply(lambda x:pd.Series({'within3':(x.stay<=3).sum(),'both':((x.stay<=3)&(x.continued==0)).sum(),'lt':(x.hit<=3).sum(),'hero':(x.rad>=6).sum()}),include_groups=False))
print(z.groupby('group').apply(lambda x:pd.Series({'low':(x.low>0).sum(),'clear':(x.left==0).sum(),'clear_low':((x.left==0)&(x.low>0)).sum(),'deny_low':((x.denied>0)&(x.low>0)).sum()}),include_groups=False))
for v in [z,z[(z.valid==1)&z.initial.between(3,5)&~z.siege&(z.wave<25)],z[(z.valid==1)&z.initial.between(3,5)&~z.siege&(z.wave<25)&(z.hp.between(1200,2300))],z[z.denied==0],z[(z.left==0)&(z.continued==0)]]:
 print(v.groupby('group').agg(n=('match','size'),games=('match','nunique'),hp=('hp','median'),initial=('initial','median'),kills=('kills','median'),duration=('duration','median'),wave=('wave','median'),hit=('hit','median'),stay=('stay','median')).round(2))
 print(v.groupby(['group','match'])[['wave','duration','hit','stay','exit6']].median().groupby('group').median().round(2))
