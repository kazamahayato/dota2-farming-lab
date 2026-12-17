"""State before a new bout of neutral damage. No future events used to select a camp."""
from transition import *
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
F=Path('pilot/entry');F.mkdir(exist_ok=True)
def export(df,name):df.to_csv(F/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.5f')
lanes=['top','mid','bot']
camps=pd.read_csv('camps.csv')[['x','y']].values
def decode(row):
 a=np.fromstring(row,sep=' ')[1:].reshape(-1,5)
 a[:,3:]+=.5
 return a
def road():
 points=[]
 for r in games:
  if r['group']!=G[-1]:continue
  with gzip.open(f"local/creeps/{r['match']}.gz",'rt') as fp:
   points.extend(decode(l)[:,[1,3,4]] for l in itertools.islice(fp,1,601,3))
 x=np.vstack(points)
 maps=[]
 for j,l in enumerate(lanes):
  u=x[x[:,0]==j,1:];qs=np.rint(u.sum(axis=1)).astype(int)
  bins=np.arange(165,341)
  line=np.array([np.median(u[qs==q,0]-u[qs==q,1]) if (qs==q).sum()>=5 else np.nan for q in bins])
  ok=np.isfinite(line)
  line=gaussian_filter1d(np.interp(bins,bins[ok],line[ok]),3)
  xy=np.c_[(bins+line)/2,(bins-line)/2]
  s=np.r_[0,np.cumsum(norm(np.diff(xy,axis=0)))]
  maps.append(pd.DataFrame(dict(lane=l,x=xy[:,0],y=xy[:,1],arc=s)))
 export(pd.concat(maps),'roads')
def game(r,roads):
 k=int(r['match']);s=int(r['slot']);side=s//5
 data=json.load(open(f'local/games/{k}.json','rb'));n=data['durationSeconds']
 pings={int(x['t']) for x in pvp(data) if s in (x['a'],x['v'])}
 frames=[];raw=[];ill=set()
 for line in Path(f'local/transition/{k}.txt').read_text().splitlines():
  a=line.split()
  if a[0]=='P':frames.append(np.array(a[1:],float));continue
  if int(a[2])!=s:continue
  t=float(a[1])
  if a[4]=='true' or not a[6].startswith('npc_dota_hero_'):
   if a[3]=='true':ill.add(t)
  elif a[3]=='false' and int(a[7])>0 and 'neutral_' in a[5]:raw.append(t)
 f=np.array(frames);ts=f[:,0];xy=f[:,1:].reshape(-1,10,2)
 def pos(t):return xy[ts.searchsorted(t,side='left')-1]
 kills=[]
 for line in Path(f'local/waves/{k}.txt').read_text().splitlines():
  a=line.split()
  if a[0]=='W' and int(a[2])==s:
   t=float(a[1])
   if t not in ill and norm(pos(t)[s]-(np.array(a[6:8],float)+.5))<=10:kills.append((t,a[4]+':'+a[5]))
 kills.sort()
 L=[(v.t,v.lane,v.x,v.y) for v in K[K.match==k].sort_values('t').itertuples() if v.t not in ill and norm(pos(v.t)[s]-[v.x,v.y])<=10]
 cr=gzip.open(f'local/creeps/{k}.gz','rt').read().splitlines()
 from functools import lru_cache
 @lru_cache(None)
 def units(t):
  u=decode(cr[t]);return u[u[:,2]!=side],u[u[:,2]==side]
 clashes=defaultdict(list)
 for e in rows(f'pilot/resources/{k}_lane.csv'):
  clashes[int(e['second']),e['lane']].append((float(e['x'])+.5,float(e['y'])+.5,int(e['ally']),int(e['enemy'])))
 prev=-100
 for t in sorted(set(raw)):
  dt=t-prev;prev=t
  if dt<4 or t<61 or t+30>=n:continue
  # strict previous integer second for spatial features
  sec=math.ceil(t)-1
  h=pos(t);p=h[s];dist=norm(camps+.5-p);j=int(dist.argmin())
  if dist[j]>8:continue
  camp=':'.join(map(str,camps[j]));c=camps[j]+.5
  coord=[]
  for i,(l,(points,arc,tree)) in enumerate(roads.items()):
   offset,ix=tree.query(c);coord.append((offset,i,points[ix],arc[ix]))
  offset,i,g,a=min(coord,key=lambda v:v[0]);l=lanes[i]
  evt=f'{k}_{t:.4f}'
  last=next((v for v in reversed(L) if v[0]<t),None)
  first=next((v for v in L if v[0]>t),None)
  check=[v for v in kills if t<=v[0]<=t+15]
  prior=next((v for v in reversed(kills) if v[0]<t),None)
  lag=t-last[0] if last else 9999
  since=t-prior[0] if prior else 9999
  base=dict(id=evt,match=k,group=r['group'],hero=r['hero'],side=side,t=t,clock=clock(t),minute=t/60,prior_gap=dt,camp=camp,x=c[0],y=c[1],hx=p[0],hy=p[1],range0=dist[j],lane=l,gx=g[0],gy=g[1],offset=offset,lag=lag,last_lane=last[1] if last else None,after_lane=int(lag<since and lag<=30),prior5=int(any(b in pings for b in range(sec-4,sec))),nw=data['players'][s]['stats']['networthPerMinute'][int(t//60)],check=int(check[0][1]==camp) if check else np.nan,first_kill=check[0][0]-t if check else np.nan)
  vs=list(itertools.takewhile(lambda v:v[1]==camp,check))
  if vs:base['last15']=vs[-1][0]-t
  mates=h[(np.arange(10)//5==side)&(np.arange(10)!=s)&(h[:,0]>0)]
  opp=h[(np.arange(10)//5!=side)&(h[:,0]>0)]
  base['mate']=min(norm(mates-g),default=200);base['opp']=min(norm(opp-g),default=200)
  for w in [10,15,20,25,30]:
   base['lh'+str(w)]=int(bool(first and first[0]<=t+w))
   base['same'+str(w)]=int(any(v[1]==l and t<v[0]<=t+w for v in L))
   base['gate'+str(w)]=int(any(v[1]==l and t<v[0]<=t+w and math.dist(v[2:],g)<=15 for v in L))
  if first:
   base.update(wait=first[0]-t,next_lane=first[1],next_x=first[2],next_y=first[3],next_gate=norm(g-first[2:]))
  for shift in [0,-3,-15,-30]:
   q=sec+shift;en,own=units(q);old=units(q-3)[0]
   rec=dict(base,shift=shift,sec=q)
   for off,idx,pt,along in coord:
    name=lanes[idx];u=en[en[:,1]==idx]
    v=own[own[:,1]==idx]
    pref=name+'_'
    if len(u):
     b=u[norm(u[:,3:]-pt).argmin(),3:]
     rec.update({pref+'x':b[0],pref+'y':b[1],pref+'dist':norm(b-pt),pref+'camp':min(norm(u[:,3:]-c))})
    clash=clashes[q,name]
    if clash:
     cx,cy,allies,foes=min(clash,key=lambda e:math.dist(e[:2],pt))
     rec.update({pref+'mx':cx,pref+'my':cy,pref+'a':allies,pref+'e':foes})
    if idx!=i:continue
    rec.update(near=min(norm(u[:,3:]-pt),default=180),own=min(norm(v[:,3:]-pt),default=180),dCamp=min(norm(u[:,3:]-c),default=180),total_near=sum(norm(u[:,3:]-pt)<=12),ally_near=sum(norm(v[:,3:]-pt)<=12))
    if clash:rec.update(fight=math.dist([cx,cy],pt),a=allies,e=foes,ratio=foes/allies)
    if len(u):
     points,arc,tree=roads[l]
     lateral,loc=tree.query(u[:,3:]);x=(arc[loc]-along)*(1 if side==0 else -1)
     nearest=norm(u[:,3:]-pt).argmin();target=u[nearest]
     approaching=old[(old[:,0]==target[0])&(old[:,1]==i)]
     rec['signed']=x[nearest];rec['lateral']=lateral[nearest]
     rec['incoming']=min(x[(x>0)&(lateral<=10)],default=180)
     rec['past']=min(-x[(x<=0)&(lateral<=10)],default=180)
     if len(approaching):rec['closing']=norm(approaching[0,3:]-pt)-rec['near']
     rec['en_count']=sum(norm(u[:,3:]-target[3:])<=8);rec['al_count']=sum(norm(v[:,3:]-target[3:])<=8)
   nums=[];nearby=[]
   for step in range(1,21):
    enemy=units(q+step)[0]
    ds=norm(enemy[enemy[:,1]==i,3:]-g)
    nums.append(sum(ds<=12));nearby.append(min(ds,default=180))
    if shift==0:
     rec['units'+str(step)]=nums[-1];rec['d'+str(step)]=nearby[-1]
   rec['supply']=int(max(nums[9:])>=2);rec['now5']=int(max(nums[:5])>=2)
   rec['seconds']=sum(v>=2 for v in nums[9:])
   rec['at10']=int(nums[9]>=2);rec['at15']=int(nums[14]>=2);rec['at20']=int(nums[19]>=2)
   yield rec
if __name__=='__main__':
 road()
 roads={}
 for l,b in pd.read_csv(F/'roads.csv').groupby('lane',sort=False):
  pts=b[['x','y']].values;roads[l]=(pts,b.arc.values,cKDTree(pts))
 a=pd.DataFrame([v for r in games for v in game(r,roads)])
 export(a,'snapshots')
 b=a[(a['shift']==0)&(a.prior_gap>=6)&(a.range0<=6)]
 export(b,'entry')
 print(b.groupby('group').agg(n=('id','size'),check=('check','mean'),checks=('check','count'),after=('after_lane','sum'),supply=('supply','mean'),gate=('gate20','mean'),lh=('lh20','mean')))
