from return_lane import *
import itertools
R0=Path('pilot/route33');R0.mkdir(exist_ok=True)
def dump(x,name):x.to_csv(R0/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.4f')
z=pd.read_csv(V/'outcomes.csv')
scope=z[(z.contact==0)&(z.died==0)].copy()
scope['rid']=scope.index
def arrivals(f,q0,q1):
 # Track first contact of fresh groups using previously unengaged unit IDs on each lane.
 out=defaultdict(list);seen={};last=defaultdict(lambda:-999)
 for q in range(q0,q1):
  a=f[q]
  for l,lane in enumerate(lanes):
   u=a[(a[:,1]==l)&(a[:,5]>0)]
   r=u[u[:,2]==0];d=u[u[:,2]==1]
   if not len(r) or not len(d):continue
   ds=norm(r[:,None,3:5]-d[None,:,3:5]);i,j=np.unravel_index(ds.argmin(),ds.shape)
   if ds[i,j]>6:continue
   mid=(r[i,3:5]+d[j,3:5])/2
   near=u[norm(u[:,3:5]-mid)<=10]
   fresh=near[[q-seen.get((l,h[0]),-100)>30 for h in near]]
   nr=sum(fresh[:,2]==0);nd=sum(fresh[:,2]==1)
   new=fresh[np.where(fresh[:,2]==0,nr,nd)>=2,0]
   mask=(np.isin(r[:,0],new)[:,None]|np.isin(d[:,0],new)[None,:])&(ds<=6)
   if q-last[l]>=8 and mask.any():
    i,j=np.unravel_index(np.where(mask,ds,np.inf).argmin(),ds.shape)
    mid=(r[i,3:5]+d[j,3:5])/2
    near=u[norm(u[:,3:5]-mid)<=10]
    out[lane].append((q,mid,set(near[:,0]),int(nr),int(nd)))
    last[l]=q
   for h in near:
    if q-last[l]<6 or q-seen.get((l,h[0]),-100)<=30:seen[l,h[0]]=q
 return out
def calc(r,v):
 k=int(r['match']);s=int(r['slot']);pos=herotrack(k);f=frames(k)
 e=arrivals(f,490,min(len(f),int(v.next_t.max()+36)))
 att=a0[(a0.match==k)&(a0.friend==0)]
 kills=defaultdict(list)
 for l in Path(f'local/waves/{k}.txt').read_text().splitlines():
  w=l.split()
  if w[0]=='W' and int(w[2])==s:
   kills[float(w[1])].append((int(w[4]),int(w[5]),float(w[3]),int(w[8]),float(w[6])+.5,float(w[7])+.5,w[-1]))
 st=json.load(open(f'local/games/{k}.json','rb'))['players'][s]['stats']
 skills=sorted([(x['time'],x['ability']) for x in st.get('abilityCastEvents') or []]+[(x['time'],x['item']) for x in st.get('itemCastEvents') or []])
 rec=[];routes=[];mob=[];meet=[]
 for b in v.itertuples():
  t=b.t;end=b.next_t;rid=b.rid
  startpt=np.array([b.x,b.y]);endpt=np.array([b.x1,b.y1])
  p0=pos(t)[s];p1=pos(end)[s]
  row=dict(rid=rid,match=k,group=b.group,hero=b.hero,side=b.side,t=t,op=b.clear_low,lane=b.lane,x=b.x,y=b.y,next_lane=b.next_lane,x1=b.x1,y1=b.y1,next_t=end,same=b.return_same,duration=end-t,cash=b.next_gold,rate=b.gold_per_min,a=b.hit,b=b.b-t-b.hit,c=b.last_wild_s-(b.b-t),d=b.after_wild,camps=b.next_camps,units=b.next_creeps,hx=p0[0],hy=p0[1],hx1=p1[0],hy1=p1[1],den=b.den2,skills=' | '.join(f'{x-t:.2f} {name}' for x,name in skills if t<=x<=end))
  m=att[(att.t-end).abs()<.0015]
  ids=set(m.idx.dropna())
  def linked(q,idxs):
   if q>end or end-q>40:return False
   return any(all(i in f[qt][:,0] for qt in range(int(q),int(end)+1)) for i in ids&idxs)
  for lane in set([b.lane,b.next_lane]):
   for q,pt,ii,nr,nd in e[lane]:
    if t-40<=q<=end+5:meet.append(dict(rid=rid,lane=lane,q=q,dt=q-t,x=pt[0],y=pt[1],nr=nr,nd=nd,linked=int(lane==b.next_lane and linked(q,ii))))
  first=next((a for a in e[b.lane] if t<a[0]<=t+45 and norm(a[1]-startpt)<68),None)
  orig=[a for a in e[b.lane] if t-40<=a[0]<=t and norm(a[1]-startpt)<35]
  actual=[a for a in e[b.next_lane] if linked(a[0],a[2]) and norm(a[1]-endpt)<32]
  for key,event in [('prior',orig[-1] if orig else None),('first',first),('linked',actual[-1] if actual else None)]:
   if event is None:continue
   q,pt,ii,nr,nd=event
   row.update({key+'_dt':q-t,key+'_x':pt[0],key+'_y':pt[1],key+'_lead':end-q,key+'_to_end':norm(pt-endpt),key+'_at':norm(pos(q)[s]-pt)})
  printables=[]
  for ti in sorted(a for a in kills if t+.0015<a<end-.0015):
   for cx,cy,wake,g,x,y0,unit in kills[ti]:
    p=pos(ti)[s];pt=np.array([cx+.5,cy+.5])
    mob.append(dict(rid=rid,match=k,t=ti,dt=ti-t,cx=cx,cy=cy,spawn=wake,gold=g,x=x,y=y0,hx=p[0],hy=p[1],unit=unit,hero_dist=norm(p-[x,y0])))
    printables.append((ti,cx,cy,wake,g))
  seen=list(dict.fromkeys((cx,cy) for ti,cx,cy,_,_ in printables))
  row['path']=' > '.join(f'{x},{y}' for x,y in seen)
  if seen:
   pts=np.array(seen)+.5;lastpt=np.array(printables[-1][1:3])+.5;row['final_camp']=','.join(map(str,printables[-1][1:3]))
   row.update(first_dist=norm(p0-pts[0]),last_dist=norm(p1-lastpt),span=norm(np.diff(pts,axis=0)).sum(),refreshed=int(any(q>t and abs(q-round(q/60)*60)<1 for _,_,_,q,_ in printables)))
   if len(pts)>1:
    row.update(pair=norm(pts[1]-pts[0]),to_return_gain=norm(pts[0]-endpt)-norm(lastpt-endpt),last_to_return=norm(lastpt-endpt),overlap=int(min(x for x,cx,cy,_,_ in printables if (cx,cy)==seen[1])<max(x for x,cx,cy,_,_ in printables if (cx,cy)==seen[0])))
   for key in ['first','linked']:
    if key+'_x' not in row:continue
    dist=norm(pts-[row[key+'_x'],row[key+'_y']]);row[key+'_to_c1']=dist[0];row[key+'_to_last']=norm(lastpt-[row[key+'_x'],row[key+'_y']])
  for dt in np.r_[np.arange(0,end-t-.0001,.2),end-t]:
   p=pos(t+dt)[s]
   routes.append(dict(rid=rid,dt=dt,x=p[0],y=p[1]))
  rec.append(row)
 return rec,routes,mob,meet
if __name__=='__main__':
 packets=[calc(r,scope[scope.match==int(r['match'])]) for r in games if int(r['match']) in set(scope.match)]
 for items,name in zip(zip(*packets),['segments','tracks','mobs','meetings']):
  w=pd.DataFrame(list(itertools.chain(*items)));dump(w,name)
  if name=='segments':
   assert np.max(abs(w.a+w.b+w.c+w.d-w.duration))<.001
   print(w[w.rid.isin([22,33,37,84,140,137,41,86,227,36,220])][['rid','t','duration','path','prior_dt','first_dt','first_x','first_y','linked_dt','linked_x','linked_y','linked_lead','x1','y1','skills']].round(1).to_string(index=False))

