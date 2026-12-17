from cycles import *
from study import pvp
from bisect import bisect_left,bisect_right
import gzip
R=Path('pilot/transitions');R.mkdir(exist_ok=True)
C=pd.read_csv(Q/'clean.csv')
K=pd.read_csv('pilot/towers/kills.csv')
people=pd.read_csv('pilot/discovery/kill_timing.csv').groupby('match').person.first()
G=['冠绝','超凡','万古','传奇','职业']
def write(df,name):df.to_csv(R/(name+'.csv'),encoding='utf-8-sig',index=False,float_format='%.5f')
def norm(x):return np.linalg.norm(x,axis=-1)
def extract(k,b):
 path=Path(f'local/transition/{k}.txt')
 if not path.exists():return []
 m=json.load(open(f'local/games/{k}.json','rb'));s=int(next(x for x in games if int(x['match'])==k)['slot'])
 st=m['players'][s]['stats']
 frames=[];hits=[[],[]];ill=[];summ=[];neutral=defaultdict(list)
 for line in path.read_text().splitlines():
  if line.startswith('P '):
   v=line.split();frames.append([float(v[1]),float(v[2+s*2]),float(v[3+s*2])]);continue
  _,t,slot,death,illusion,name,atk,amt=line.split();t=float(t)
  if int(slot)!=s:continue
  jungle='neutral_' in name
  if not jungle and ('goodguys' in name)!=(s>=5):continue
  if illusion=='true' or not atk.startswith('npc_dota_hero_'):
   if death=='true':(ill if illusion=='true' else summ).append(t)
  elif death=='false' and int(amt)>0:hits[int(jungle)].append(t)
 for line in Path(f'local/waves/{k}.txt').read_text().splitlines():
  v=line.split()
  if v[0]=='W' and int(v[2])==s:neutral[float(v[1])].append([float(v[6])+.5,float(v[7])+.5])
 f=np.array(frames);ts=f[:,0];xy=f[:,1:];assert (np.diff(ts)>0).all()
 def pos(t):return xy[ts.searchsorted(t,side='right')-1]
 def gap(x,y):return norm(x-y) if min(*x,*y)>0 else np.nan
 def seg(a,z):
  p=xy[(ts>=a)&(ts<=z)]
  if not len(p) or p.min()<0:return np.nan
  return norm(np.diff(p,axis=0)).sum()
 damage={x['t'] for x in pvp(m) if s in (x['a'],x['v'])}
 creeps=gzip.open(f'local/creeps/{k}.gz','rt').read().splitlines()
 def wave(t,p):
  u=np.fromstring(creeps[int(t)],sep=' ')[1:].reshape(-1,5)
  u=u[u[:,2]!=s//5,3:]+.5
  ds=norm(u-p)
  return min(ds,default=200),sum(ds<=10)
 lane={t:(z[['x','y']].mean().values,z.role_lane.iloc[0]) for t,z in K[K.match==k].groupby('t')}
 result=[]
 for r in b.itertuples():
  t,u,v,w=r.pre_last,r.j_first,r.j_last,r.post_first
  a,c,d,e=map(pos,(t,u,v,w))
  ca=np.array([float(x)+.5 for x in r.wave_ids.split('@')[0].split(':')])
  cz=np.array([float(x)+.5 for x in r.wave_ids.split(' | ')[-1].split('@')[0].split(':')])
  start,l0=lane.get(t,(np.array([np.nan]*2),None));end,l1=lane.get(w,(np.array([np.nan]*2),None))
  old=xy[(ts>=t)&(ts<=w)]
  z=dict(cycle=r.cycle,person=people[k],minute=t/60,nw=st['networthPerMinute'][int(t//60)],dead=int((old<0).any()),pvp=int(any(int(t)<=x<=int(w) for x in damage)),illusion=int(any(t<=tick<=w for tick in ill)),lane0=l0,lane1=l1,return_same=int(l0==l1) if l0 and l1 else np.nan,
   out_dist=gap(a,c),back_dist=gap(d,e),out_path=seg(t,u),back_path=seg(v,w),camp_out=gap(start,ca),camp_back=gap(end,cz),lane_delta=gap(start,end),unit_out=gap(start,np.mean(neutral[u],axis=0)),unit_back=gap(end,np.mean(neutral[v],axis=0)),camp_x=ca[0],camp_y=ca[1],x0=start[0],y0=start[1],x1=end[0],y1=end[1],
   lane_before=wave(t,ca)[0],lane_at_end=wave(v,cz)[0],nearby_at_end=wave(v,cz)[1],phase=t%30,
   blink=sum(t<=i['time']<=w and 'blink' in i['ability'] for i in st.get('abilityCastEvents') or []),
   tp=sum(t<=i['time']<=w and 'tpscroll' in i['item'] for i in st.get('itemCastEvents') or []))
  z['summon']=int(any(t<=i<=w for i in summ))
  z['ill_pre']=int(t in ill);z['ill_j']=int(any(u<=i<=v for i in ill));z['ill_post']=int(w in ill)
  z['manta']=int(any(i['item']=='item_manta' and t-20<=i['time']<=w for i in st.get('itemCastEvents') or []))
  z['fury']=int(any(i['item']=='item_bfury' and i['t']<=t for i in st.get('itemGains') or []))
  z['hero_to_camp']=gap(a,ca)
  z['hero_to_lane']=gap(d,end)
  z['lane_near_exit']=wave(t,a)[0]
  z['lane_near_camp']=wave(u,ca)[0]
  z['lane_near_hero']=wave(v,d)[0]
  z['out_disruption']=int(any(int(t)<=h<=int(u) for h in damage))
  z['back_disruption']=int(any(int(v)<=h<=int(w) for h in damage))
  for lab,x,y,point in [('out',t,u,ca),('back',v,w,end)]:
   p=(ts>=x)&(ts<=y)
   if not p.any() or not np.isfinite(point).all():continue
   dest=norm(xy[p]-point)
   arrive=ts[p][dest<=6]
   z[lab+'_arrive']=float(arrive[0]-x) if len(arrive) else np.nan
   z[lab+'_near_time']=float(y-arrive[0]) if len(arrive) else np.nan
  z['d0']=gap(a,start);z['d1']=gap(c,np.mean(neutral[u],axis=0));z['d2']=gap(d,np.mean(neutral[v],axis=0));z['d3']=gap(e,end)
  for name,pt in zip(['pre','first','last','post'],[a,c,d,e]):
   z[name+'_x'],z[name+'_y']=pt
  z['remote']=int(any(x>10 for x in [gap(a,start),gap(e,end),gap(c,ca),gap(d,cz)]))
  for lab,j,x,y in [('out',1,t,u),('back',0,v,w)]:
   events=[h for h in hits[j] if x<=h<=y+.001]
   if events:
    z[lab+'_wait']=max(0,min(events)-x);z[lab+'_finish']=max(0,y-min(events))
  result.append(z)
 return result
if __name__=='__main__':
 out=pd.DataFrame([v for k,b in C.groupby('match') for v in extract(k,b)])
 df=C.merge(out,on='cycle');print(df.match.nunique(),len(df))
 z=df[df.waves==1];print(z.groupby('group')[['gap','illusion','remote','pvp','dead','return_same','camp_out','camp_back','out_path','back_path','lane_at_end','nw']].mean().round(2).to_string())
 print(z.groupby('group')[['out_wait','back_wait','out_finish','back_finish']].count())
 write(df,'segments')

