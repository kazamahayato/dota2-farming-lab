from hp_waves import *
B=Path('pilot/meeting');B.mkdir(exist_ok=True)
def put(x,name):x.to_csv(B/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.4f')
def game(r,att,targets):
 k=int(r['match']);s=int(r['slot'])
 u=frames(k);n=len(u)
 m=json.load(open(f'local/games/{k}.json','rb'))
 lost={e['building'].removeprefix('npc_dota_'):e['time'] for e in m.get('buildingKills') or []}
 towers={}
 for l in Path(f'local/deaths/{k}.txt').read_text().splitlines():
  if l.startswith('T '):
   _,x,y,a,b=l.split();towers[int(x),int(y)]=[float(a),float(b)]
 tw={b['name']:towers[b['x'],b['y']] for b in m['buildings'] if 'tower' in b['name'] and (b['x'],b['y']) in towers}
 hit=defaultdict(list)
 for a in att[att.match==k].itertuples():
  if np.isfinite(a.idx):hit[int(a.lane)].append(a)
 # Track the engagement of arriving units, not a residual brawl on the same spot.
 snapshots=[{} for _ in lanes];arrivals=[[] for _ in lanes]
 seen=[{} for _ in lanes];last=[-100]*3
 for w in rows(f'pilot/resources/{k}_lane.csv'):
  q=int(w['second']);l=lanes.index(w['lane'])
  if q>=n:continue
  ref=np.array([float(w['x'])+.5,float(w['y'])+.5])
  a=u[q];a=a[(a[:,1]==l)&(norm(a[:,3:5]-ref)<=10)]
  x=a[a[:,2]==0];y=a[a[:,2]==1]
  if not len(x) or not len(y):continue
  d=norm(x[:,None,3:5]-y[None,:,3:5])
  i,j=np.unravel_index(d.argmin(),d.shape)
  if d[i,j]>6:continue
  p=(x[i,3:5]+y[j,3:5])/2
  f0=[idx for idx in x[:,0] if q-seen[l].get(idx,-100)>30]
  f1=[idx for idx in y[:,0] if q-seen[l].get(idx,-100)>30]
  fresh=np.zeros_like(d,dtype=bool)
  if len(f0)>=2:fresh[np.isin(x[:,0],f0),:]=True
  if len(f1)>=2:fresh[:,np.isin(y[:,0],f1)]=True
  ok=(d<=6)&fresh
  if ok.any() and q-last[l]>=8:
   ii,jj=np.unravel_index(np.where(ok,d,np.inf).argmin(),d.shape)
   incoming=(x[ii,3:5]+y[jj,3:5])/2
   arrivals[l].append((q,incoming,set(a[:,0]),len(f0),len(f1)));last[l]=q
  if q-last[l]<6:
   for idx in a[:,0]:seen[l][idx]=q
  else:
   for idx in a[:,0]:
    if idx in seen[l] and q-seen[l][idx]<=30:seen[l][idx]=q
  snapshots[l].setdefault(q,[]).append(p)
 results=[]
 for l,lane in enumerate(lanes):
  tr,arc=roads[l];events=arrivals[l]
  if not events:continue
  times=np.array([x[0] for x in events])
  marker=np.array([x[1] for x in events])
  ar=arc[tr.query(marker)[1]]
  tlist=targets[(targets.match==k)&(targets.lane==lane)]
  marks={x.sec:x for x in tlist.itertuples()}
  dmg=hit[l];ds=np.array([a.t for a in dmg]);hitxy=np.array([[a.x,a.y] for a in dmg])
  for q,points in snapshots[l].items():
   v=marks.get(q);prior=times.searchsorted(q,side='right')-1
   age=q-times[prior] if prior>=0 else 100
   if v is None and (age%3 or age>24):continue
   if v is not None:
    p=min(points,key=lambda pt:math.dist(pt,[v.x,v.y]))
    if math.dist(p,[v.x,v.y])>10:continue
   else:p=points[0]
   field=u[q];field=field[field[:,1]==l]
   loc=norm(field[:,3:5]-p)
   units=field[loc<=10]
   xs=units[units[:,2]==0];ys=units[units[:,2]==1]
   if min(len(xs),len(ys))<1:continue
   treeDist,ii=tr.query(p);start=arc[ii]
   # First encounter in this lane with a newly arriving pack, avoiding repeated detections of the initial pack.
   current=set(field[loc<=14,0]);nxt=None
   for j in range(prior+1,len(events)):
    t,w,ids,nr,nd=events[j]
    if t>q+45:break
    if abs(ar[j]-start)>68 or t-q<3:continue
    if len(ids-current)<2:continue
    nxt=j;break
   if nxt is None:continue
   t,w,ids,nr,nd=events[nxt]
   hits=dmg[ds.searchsorted(q):ds.searchsorted(t)]
   local=[a for a in hits if (a.idx in current or a.idx in ids or min(math.dist([a.x,a.y],p),math.dist([a.x,a.y],w))<=24)]
   focal=[a for a in local if a.slot==s and a.direct and a.distance<=10]
   others=[a for a in local if not(a.slot==s and a.direct and a.distance<=10)]
   if v is None and local:continue
   ishit=v is not None and len(focal)>0
   if v is not None and not ishit:continue
   ax=arc[tr.query(field[:,3:5])[1]]-start
   b=dict(match=k,group=r['group'],hero=r['hero'],side=s//5,lane=lane,sec=q,time=clock(q),age=age,focus=int(ishit),next_sec=t,next_time=clock(t),elapsed=t-q,x=p[0],y=p[1],nx=w[0],ny=w[1],arc=start,narc=ar[nxt],length=norm(w-p),shift=(ar[nxt]-start)*(1-2*(s//5)),fresh_r=nr,fresh_d=nd,
          old_in_next=len(current&ids),interfere=int(bool(others)),others=sum(h.amount for h in others),player=sum(h.amount for h in focal),denies=sum(h.friend and h.left==0 for h in focal),lh=sum(not h.friend and h.left==0 for h in focal))
   for team,d in enumerate([xs,ys]):
    prefix=['r','d'][team]
    b[prefix+'n']=len(d);b[prefix+'hp']=d[:,5].sum();b[prefix+'mx']=d[:,6].sum()
    b[prefix+'low']=sum(d[:,5]<=d[:,6]*.5)
    gap=-ax*(1-2*team);ds1=np.sort(gap[(field[:,2]==team)&(gap>13)])
    b[prefix+'gap']=min(80,ds1[1] if len(ds1)>=2 else 80)
    side=['goodguys','badguys'][team];key=side+'_tower1_'+lane;tp=tw[key]
    b[prefix+'t1_now']=math.dist(p,tp);b[prefix+'t1_next']=math.dist(w,tp)
    b[prefix+'tower']=min([math.dist(p,pt) for name,pt in tw.items() if name.startswith(side) and name.endswith(lane) and lost.get(name,1e6)>q]+[100])
   b['pre_hp']=(b['rhp']-b['dhp'])*(1-2*(s//5))
   b['post_hp']=v.net10 if ishit else None
   results.append(b)
 return results
if __name__=='__main__':
 att=pd.read_csv(H/'attacks.csv');targets=pd.read_csv(H/'focus.csv')
 data=[]
 for r in games:data.extend(game(r,att,targets))
 a=pd.DataFrame(data);put(a,'positions')
 print(a.groupby(['lane','focus']).agg(n=('age','size'),age=('age','median'),delay=('elapsed','median'),shift=('shift','median'),length=('length','median'),intervene=('interfere','mean')))
