from entry import *
from functools import lru_cache
H=Path('pilot/health');H.mkdir(exist_ok=True)
def savehp(x,name):x.to_csv(H/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.4f')
def hpfile(k):
 with gzip.open(f'local/lanehp/{k}.gz','rt') as fp:
  for row in fp:yield row
def frames(k):
 with np.load(f'local/lanehp/{k}.npz') as z:
  return np.split(z['units'],z['edges'])
def herotrack(k):
 f=np.array([np.fromstring(l[2:],sep=' ') for l in Path(f'local/transition/{k}.txt').read_text().splitlines() if l.startswith('P ')])
 times=f[:,0];positions=f[:,1:].reshape(-1,10,2)
 return lambda t:positions[max(0,times.searchsorted(t,side='right')-1)]
def matchlog(r):
 k=int(r['match']);s=int(r['slot'])
 pos=herotrack(k)
 snap=[];changes=defaultdict(list);combat=[]
 for l in hpfile(k):
  if l[0]=='P':
   a=np.fromstring(l[2:],sep=' ')
   assert a[0]==len(snap)
   snap.append(a[1:].reshape(-1,8))
  elif l[0]=='U':
   _,t,idx,before,after,mx,x,y=l.split()
   if int(before)>int(after):
    changes[int(float(t))].append((float(t),int(idx),int(after),int(before)-int(after),float(x),float(y),None))
  else:combat.append(l.split())
 for l in Path(f'local/deaths/{k}.txt').read_text().splitlines():
  if l[0]!='D':continue
  _,t,lane,rad,x,y,idx,siege=l.split()
  changes[int(float(t))].append((float(t),int(idx),0,0,float(x),float(y),int(rad=='false')))
 u=np.vstack(snap);n=len(snap)
 np.savez_compressed(f'local/lanehp/{k}.npz',units=u.astype('float32'),edges=np.cumsum([len(a) for a in snap])[:-1])
 result=[];used=set()
 @lru_cache(None)
 def lookup(sec):return {int(b[0]):b for b in snap[sec]}
 for _,time,slot,ill,name,atk,dmg,hp,x,y in sorted(combat,key=lambda z:float(z[1])):
  t=float(time);p=int(slot);q=int(t);amount=int(dmg);hp=int(hp);team=int('badguys' in name)
  if not 0<=t<n-1 or amount<=0 or p<0 or p>9:continue
  personal=ill=='false' and atk.startswith('npc_dota_hero_')
  cand=[]
  for change in changes[q]+changes[q+1]:
   et,idx,left,loss,x,y,td=change
   if left!=hp or not -.002<=et-t<=.136 or (td!=None and td!=team) or change in used:continue
   obj=lookup(q).get(idx)
   if obj is None or obj[2]!=team or math.dist([x,y],obj[3:5])>9:continue
   if hp and abs(loss-amount)>max(3,.03*amount):continue
   ds=math.dist(pos(t)[p],[x,y])
   cost=abs(et-t-.0667)*100+min(ds,100)*.05*personal+(abs(loss-amount)*.02 if hp else 0)
   cand.append((cost,change,ds))
  b=dict(match=k,t=t,slot=p,own=int(s==p),direct=int(personal),friend=int(team==p//5),amount=amount,left=hp,target=name,attacker=atk,n=len(cand))
  if cand:
   _,ch,ds=min(cand);used.add(ch)
   et,idx,_,_,x,y,_=ch
   obj=lookup(q)[idx]
   b.update(idx=idx,x=x,y=y,lag=et-t,lane=int(obj[1]),mx=obj[6],distance=ds)
  result.append(b)
 good=(u[:,5]>0)&(u[:,6]>0)&(u[:,5]<=u[:,6])
 return result,dict(match=k,n=n,points=len(u),good=good.sum(),minhp=u[:,5].min(),maxhp=u[:,5].max(),invalid=(~good).sum(),injured=sum(u[:,5]<u[:,6]))
if __name__=='__main__':
 logs=[];summary=[]
 for r in games:
  x,y=matchlog(r);logs+=x;summary.append(y)
 z=pd.DataFrame(logs);a=pd.DataFrame(summary)
 savehp(z,'attacks');savehp(a,'audit')
 print(a.sum())
 print(z.query('own==1 and direct==1').groupby(['friend',z.left==0]).agg(n=('t','size'),matched=('idx','count'),unique=('n',lambda a:(a==1).sum()),dist=('distance','median')))
