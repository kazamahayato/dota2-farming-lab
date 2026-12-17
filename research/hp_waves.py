from hp_data import *
roads={}
for l,b in pd.read_csv(F/'roads.csv').groupby('lane'):
 roads[lanes.index(l)]=(cKDTree(b[['x','y']].values),b.arc.values)
def get(r,att,tracked):
 k=int(r['match']);s=int(r['slot']);side=s//5
 pos=herotrack(k);units=frames(k);n=len(units)
 m=json.load(open(f'local/games/{k}.json','rb'))
 st=m['players'][s]['stats']
 pvp_t={int(x['t']) for x in pvp(m) if s in (x['a'],x['v'])}
 log=defaultdict(list)
 raw=att[att.match==k].sort_values('t')
 for x in raw[raw.idx.notna()].itertuples():log[int(x.t)].append(x)
 @lru_cache(None)
 def cells(q):return {int(x[0]):x for x in units[q] if x[5]>0}
 out=[]
 def evalwave(mode,q,l,pt,tag,rad=10):
  if q<1 or q+20>=min(n,m['durationSeconds']):return
  sides=[{},{}]
  for i,a in cells(q).items():
   if a[1]==l and math.dist(a[3:5],pt)<=rad:sides[int(a[2]!=side)][i]=a
  ally,enemy=sides
  if not enemy:return
  h=pos(q);p=h[s]
  if min(p)<=0:return
  mates=h[(np.arange(10)//5==side)&(np.arange(10)!=s)&(h[:,0]>0)]
  foes=h[(np.arange(10)//5!=side)&(h[:,0]>0)]
  rec=dict(group=r['group'],hero=r['hero'],match=k,sec=q,time=clock(q),mode=mode,side=side,lane=lanes[l],x=pt[0],y=pt[1],hx=p[0],hy=p[1],dist=norm(p-pt),mate=min(norm(mates-pt),default=200),foe=min(norm(foes-pt),default=200),minute=q/60,nw=st['networthPerMinute'][q//60],prior=int(any(i in pvp_t for i in range(q-5,q))),pvp=int(any(i in pvp_t for i in range(q,q+10))),**tag)
  tr,arc=roads[l];start=arc[tr.query(pt)[1]];sign=1-2*side
  rec['arc']=start
  for name,d in zip(['a','e'],sides):
   rec[name+'ids']=' '.join(map(str,sorted(d)))
   rec[name+'max']=sum(float(a[6]) for a in d.values())
   rec[name+'siege']=sum(a[7] for a in d.values())
   rec[name+'low']=sum(a[5]/a[6]<=.5 for a in d.values())
  w0=rec['amax']+rec['emax']
  # Keep precisely the initial units. Include damage only while that unit is still present.
  alive=[set(ally),set(enemy)];hits=[];other=[];steps=[];moved=set()
  for dt in range(21):
   cur=cells(q+dt)
   for j in (0,1):
    alive[j]={idx for idx in alive[j] if idx in cur and cur[idx][1]==l and int(cur[idx][2]!=side)==j}
   if dt<10:
    for z in log[q+dt]:
     if z.idx not in alive[0] and z.idx not in alive[1]:continue
     if z.own and z.direct and z.distance<=10:hits.append(z)
     else:other.append(z)
   if dt not in (0,3,5,8,10,15,20):continue
   for j,name in enumerate(['a','e']):
    hp=sum(float(cur[i][5]) for i in alive[j])
    rec[name+str(dt)]=len(alive[j]);rec[name+'hp'+str(dt)]=hp
    if dt>=10 and j==0 and alive[j]:
     ar=arc[tr.query(np.array([cur[i][3:5] for i in alive[j]]))[1]]
     for idx,adv in zip(alive[j],sign*(ar-start)):
      if adv>=10:moved.add(idx)
   rec['net'+str(dt)]=rec['ahp'+str(dt)]-rec['ehp'+str(dt)]
   rec['balance'+str(dt)]=rec['net'+str(dt)]/w0
   if dt in (10,20):
    rec['advance'+str(dt)]=len(moved)
    for j,name in enumerate(['a','e']):
     z=[a for a in cur.values() if a[1]==l and int(a[2]!=side)==j and math.dist(a[3:5],pt)<=12]
     rec[name+'zone'+str(dt)]=sum(a[5] for a in z)
  rec['count0']=rec['a0']-rec['e0']
  rec['share0']=rec['ahp0']/(rec['ahp0']+rec['ehp0'])
  rec['engage']=int(bool(hits));rec['first']=hits[0].t-q if hits else np.nan
  rec['controlled']=int(not other)
  rec['others']=sum(x.amount for x in other)
  rec['others_a']=sum(x.amount for x in other if x.idx in ally)
  rec['others_e']=sum(x.amount for x in other if x.idx in enemy)
  rec['last']=max((x.t-q for x in hits),default=np.nan)
  for name,friend in [('deny',1),('attack',0)]:
   a=[x for x in hits if x.friend==friend]
   rec[name]=len(a)
   rec[name+'_dmg']=sum(x.amount for x in a)
   rec[name+'_lh']=sum(x.left==0 for x in a)
   rec[name+'_nonkill']=sum(x.left>0 for x in a)
   rec[name+'_time']=a[0].t-q if a else np.nan
   rec[name+'_hp']=min((a[0].left+a[0].amount)/a[0].mx,1) if a else np.nan
   rec[name+'_early']=sum(x.amount for x in a if x.t<q+3)
   rec[name+'_unique']=sum(x.amount for x in a if x.n==1)
  for dt in [3,5,8,10]:
   rec['delta'+str(dt)]=rec['net'+str(dt)]-rec['net0']
   rec['rel'+str(dt)]=rec['delta'+str(dt)]/w0
   rec['clear'+str(dt)]=int(rec['e'+str(dt)]==0)
   rec['lead'+str(dt)]=int(rec['net'+str(dt)]>0)
   rec['retain'+str(dt)]=int(rec['a'+str(dt)]>0 and rec['e'+str(dt)]==0)
  rec['push']=int(rec['advance20']>0)
  out.append(rec)
 # Select the first attack after 8 s without any personal lane damage.
 last=-100
 for z in raw[(raw.own==1)&(raw.direct==1)].itertuples():
  dt=z.t-last;last=z.t
  if dt<8 or not (z.distance<=10) or pd.isna(z.idx):continue
  q=int(z.t);target=cells(q)[z.idx]
  evalwave('attack',q,int(z.lane),target[3:5],dict(gap=dt,initial_friendly=z.friend,unique=int(z.n==1),hit_t=z.t))
 # First local clash involving at least two newly encountered enemies on this lane.
 seen={};last=[-100]*3
 for w in rows(f'pilot/resources/{k}_lane.csv'):
  q=int(w['second']);l=lanes.index(w['lane']);pt=np.array([float(w['x'])+.5,float(w['y'])+.5])
  if q>=n:break
  new=0
  for idx,a in cells(q).items():
   if a[2]==side or a[1]!=l or math.dist(a[3:5],pt)>10:continue
   if q-seen.get(idx,-100)>20:new+=1
   seen[idx]=q
  if new<2 or q-last[l]<12 or math.dist(pos(q)[s],pt)>30:continue
  last[l]=q
  evalwave('clash',q,l,pt,dict(new=new))
 # Follow up original tracked packs in a fixed 10 s snapshot, target may still be travelling.
 for v in tracked[tracked.match==k].itertuples():
  q=v.sec+10;l=lanes.index(v.lane)
  ids=set(map(int,v.ids.split()))
  for j in range(v.sec,q+1):ids.intersection_update(cells(j))
  if not ids:continue
  pt=np.median([cells(q)[i][3:5] for i in ids],axis=0)
  earlier=int(any(z.idx in ids and z.own and z.direct and z.distance<=10 for t in range(v.sec,q) for z in log[t]))
  evalwave('tracked',q,l,pt,dict(origin=v.sec,live12=v.live12,near0=v.near,got_after=v.recover,got_any=v.got_any,priorhit=earlier,n10pack=len(ids)))
 return out
if __name__=='__main__':
 att=pd.read_csv(H/'attacks.csv');tracked=pd.read_csv(F/'tracked.csv')
 res=[]
 for r in games:
  res+=get(r,att,tracked)
 x=pd.DataFrame(res);savehp(x,'waves')
 print(x.groupby(['mode','group']).agg(n=('sec','size'),games=('match','nunique'),both=('a0',lambda a:(a>0).sum()),participation=('engage','mean'),lh=('attack_lh','mean'),denies=('deny_lh','mean'),delta=('delta5','mean'),mean0=('net0','mean'),lead=('retain10','mean'),advance=('push','mean')).round(2).to_string())
