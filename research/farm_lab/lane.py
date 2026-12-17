"""30-second forward model for waves already active. No future replay observations in evolve()."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'local/farm_extract/deps'))
from frames import *
from numba import njit
import math
names=['top','mid','bot']
roads=[]
for i,b in pd.read_csv(HERE/'roads_train.csv').groupby('lane'):
 arc=np.arange(0,b.arc.max(),.1)
 xy=np.c_[np.interp(arc,b.arc,b.x),np.interp(arc,b.arc,b.y)]
 roads.append((xy,cKDTree(xy)))
def towers(m,g):
 xy={}
 for l in (ROOT/f'local/deaths/{m}.txt').read_text().splitlines():
  if l.startswith('T '):
   _,x,y,a,b=l.split()
   xy[int(x),int(y)]=float(a),float(b)
 out=[]
 for t in g['towers']:
  name=t['name']
  if 'tower4' in name:continue
  death=next((k['time'] for k in g['buildingKills'] if k['building']=='npc_'+name),1e6)
  pos=xy.get((t['x'],t['y']),(t['x']+1,t['y']+1))
  out.append([names.index(name.split('_')[-1]),int('badguys' in name),*pos,death])
 return np.array(out)
def start(a,lane,tow,q):
 # branch has one state array. Columns ID, side, x,y,hp,maxHP, class, path arc, attack clock, target.
 b=a[a[:,1]==lane]
 t=tow[(tow[:,0]==lane)&(tow[:,4]>q)]
 z=np.zeros((len(b)+len(t),10))
 z[:len(b),:7]=b[:,[0,2,3,4,5,6,7]]
 z[len(b):,1:4]=t[:,1:4]
 z[len(b):,4:7]=[100000,100000,4]
 z[:,7]=roads[lane][1].query(z[:,2:4])[1]*.1
 z[:,8]=.2
 z[:,9]=-1
 return z,len(b)
@njit(cache=True)
def evolve(z,n,road,horizon,mode,actor,ax,ay,delay,power,period):
 # mode 0 natural, 1 last hit, 2 last hit + deny, 3 sustained, 4 leave after two kills.
 steps=5
 out=np.zeros((horizon+1,n,5));hits=np.zeros((horizon*5+1+8*n,3))
 log=0;alive_kills=0;ready=delay
 radii=(1.,4.,5.45,0.,5.5)
 for step in range(horizon*steps+1):
  dt=step/steps
  if step%steps==0:out[step//steps,:,:]=z[:n,:5]
  if step==horizon*steps:break
  # Script actor stands at a specified point. No free attacks on inaccessible targets.
  if mode>=5 and step>=int(round(delay*steps)):
   # Local pressure test, after-measurement hypothesis. Pulse values are not a hero spell model.
   elapsed=step-int(round(delay*steps))
   pulse=75 if elapsed==0 else (255 if elapsed==13 else (125 if elapsed==17 else (27 if elapsed in (4,7,9,12,14) else 0)))
   if pulse>0 and mode in (5,7):
    for j in range(n):
     if z[j,4]>0 and z[j,1]!=actor and (z[j,2]-ax)**2+(z[j,3]-ay)**2<=5**2:
      z[j,4]-=pulse
      hits[log,0]=dt;hits[log,1]=z[j,0];hits[log,2]=pulse;log+=1
  if 0<mode<=4 and dt>=ready and not (mode==4 and alive_kills>=2):
   best=-1;cost=1e6
   for j in range(n):
    hp=z[j,4];friend=z[j,1]==actor
    if hp<=0 or (z[j,2]-ax)**2+(z[j,3]-ay)**2>5**2:continue
    if friend and (mode!=2 or hp>min(power,.5*z[j,5])):continue
    if mode<=2 and hp>power:continue
    if hp+friend*1e3<cost:best=j;cost=hp+friend*1e3
   if best>=0:
    z[best,4]-=power
    if z[best,4]<=0 and z[best,1]!=actor:alive_kills+=1
    hits[log,0]=dt;hits[log,1]=z[best,0];hits[log,2]=power;log+=1;ready=dt+period
  damage=np.zeros(len(z))
  for j in range(len(z)):
   if z[j,4]<=0:continue
   k=int(z[j,6]);side=z[j,1]
   target=int(z[j,9]);radius=radii[k]
   if target>=0 and (z[target,4]<=0 or (z[j,2]-z[target,2])**2+(z[j,3]-z[target,3])**2>(radius+.75)**2):target=-1
   if target<0:
    nearest=radius**2
    for b in range(len(z)):
     if z[b,1]==side or z[b,4]<=0 or (k==4 and b>=n):continue
     dist=(z[j,2]-z[b,2])**2+(z[j,3]-z[b,3])**2
     if dist<=nearest:target=b;nearest=dist
   z[j,9]=target
   if target>=0:
    if z[j,8]<=dt:
     attack=90. if k==4 else (40. if k==2 else (27. if k==1 else 22.))
     damage[target]+=attack*(.89 if z[target,6]==0 else 1.)
     z[j,8]=dt+(3. if k==2 else 1.)
   elif k!=4:
    if mode in (6,7) and delay<=dt<delay+3.6 and side!=actor and (z[j,2]-ax)**2+(z[j,3]-ay)**2<=25:continue
    s=z[j,7]
    u=max(0,min(len(road)-1,int(round(s*10))))
    s+=(1-2*side)*325/128/steps
    v=max(0,min(len(road)-1,int(round(s*10))))
    for a in range(2):z[j,2+a]=road[v,a]+.85*(z[j,2+a]-road[u,a])
    z[j,7]=s
    if s<-.5 or s>len(road)/10+.5:z[j,4]=0
  z[:,4]-=damage
 return out,hits[:log]
@njit(cache=True)
def event(steps):
 # A new group needs at least 2 fresh neighbours on one side. Warm-up contains 31 s plus t0.
 seen={-1:-500};last=-100
 for t in range(len(steps)):
  z=steps[t];n=len(z)
  mind=36.00001;i=-1;j=-1
  for a in range(n):
   if z[a,4]<=0 or z[a,1]!=0:continue
   for b in range(n):
    if z[b,4]<=0 or z[b,1]!=1:continue
    d=(z[a,2]-z[b,2])**2+(z[a,3]-z[b,3])**2
    if d<mind:mind=d;i=a;j=b
  if i<0:continue
  x=(z[i,2]+z[j,2])/2;y=(z[i,3]+z[j,3])/2
  near=np.zeros(n,np.bool_);fresh=np.zeros(n,np.bool_)
  nr=0;nd=0
  for a in range(n):
   if z[a,4]<=0 or (z[a,2]-x)**2+(z[a,3]-y)**2>100:continue
   near[a]=True;key=int(z[a,0])
   if key not in seen or t-seen[key]>30:
    fresh[a]=True
    if z[a,1]==0:nr+=1
    else:nd+=1
  if t-last>=8 and (nr>=2 or nd>=2):
   dmin=36.00001;found=False
   for a in range(n):
    if z[a,4]<=0 or z[a,1]!=0:continue
    for b in range(n):
     if z[b,4]<=0 or z[b,1]!=1:continue
     if not ((fresh[a] and nr>=2) or (fresh[b] and nd>=2)):continue
     d=(z[a,2]-z[b,2])**2+(z[a,3]-z[b,3])**2
     if d<dmin:
      dmin=d;found=True;x=(z[a,2]+z[b,2])/2;y=(z[a,3]+z[b,3])/2
   if found:
    if t>31:return float(t-31),x,y
    last=t
  for a in range(n):
   if near[a] and (t-last<6 or not fresh[a]):seen[int(z[a,0])]=t
 return np.nan,np.nan,np.nan
def actual(f,l):
 out=np.zeros((len(f),max(len(a) for a in f),5))
 for t,a in enumerate(f):
  b=a[a[:,1]==l];out[t,:len(b),:]=b[:,[0,2,3,4,5]]
 return out
def forecast(z,n,l,past,mode=0,actor=0,anchor=(0.,0.),delay=0.,power=90.,period=1.):
 future,hits=evolve(z.copy(),n,roads[l][0],30,mode,actor,*anchor,float(delay),float(power),float(period))
 window=np.zeros((62,max(past.shape[1],n),5))
 assert past.shape[0]==32
 window[:32,:past.shape[1]]=past
 window[32:,:n]=future[1:]
 return event(window),future,hits
def error(row):
 if np.isfinite(row[0]) and np.isfinite(row[3]):
  return abs(row[0]-row[3]),math.hypot(row[1]-row[4],row[2]-row[5])
 return np.nan,np.nan
def bench(offset=1):
 att=pd.read_csv(ROOT/'pilot/health/attacks.csv')
 rows=[]
 for r in pd.read_csv(HERE/'manifest.csv').itertuples():
  m=r.match;g=game(m);f=frames(m);tow=towers(m,g)
  sub=att[att.match==m]
  for l in range(3):
   obs=actual(f,l)
   times=sub[sub.lane==l].t.values
   unknown=sub[sub.lane.isna()].t.values
   for q in range(600+offset,1171+offset,30):
    observed=event(obs[q-31:q+31])
    z,n=start(f[q],l,tow,q)
    pred,_,_=forecast(z,n,l,obs[q-31:q+1])
    dt,dx=error((*observed,*pred))
    hits=((times>q)&(times<=q+30)).sum()
    missing=((unknown>q)&(unknown<=q+30)).sum()
    rows.append(dict(match=m,directory=r.directory,fold=r.fold,lane=names[l],q=q,hits=hits,unmapped=missing,real=observed[0],x=observed[1],y=observed[2],pred=pred[0],px=pred[1],py=pred[2],error_t=dt,error_xy=dx))
 df=pd.DataFrame(rows)
 suffix='' if offset==1 else '_offset'+str(offset)
 save(df,'lane_test'+suffix)
 report=[]
 for split,v in [('dev',df[(df.fold!=0)&(df.directory=='dota_v7031')]),('holdout',df[(df.fold==0)&(df.directory=='dota_v7031')]),('other_versions',df[df.directory!='dota_v7031'])]:
  for tag,u in [('all',v),('no_mapped_hit',v[v.hits==0]),('with_hit',v[v.hits>0])]:
   yes=u.real.notna();known=u.pred.notna()
   report.append(dict(split=split,exposure=tag,n=len(u),games=u.match.nunique(),both=(yes&known).sum(),miss=(yes&~known).sum(),false_alarm=(~yes&known).sum(),neither=(~yes&~known).sum(),time50=u.error_t.median(),xy50=u.error_xy.median(),time90=u.error_t.quantile(.9),xy90=u.error_xy.quantile(.9)))
 save(report,'lane_metrics'+suffix)
 print(pd.DataFrame(report).round(2).to_string(index=False))
if __name__=='__main__':bench(int(sys.argv[1]) if len(sys.argv)>1 else 1)


