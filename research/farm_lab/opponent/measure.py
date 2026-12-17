"""Build outgoing waves from barracks departures, then attribute enemy damage and pairing to AM."""
from pathlib import Path
import gzip,math,json,collections,csv,sys
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from collections import defaultdict, Counter
here=Path(__file__).resolve().parent
base=here.parents[1];cache=base/'local'/'opp'
legacy={r["match"]:r['group'] for r in csv.DictReader(open(here.parent/'coverage.csv',encoding='utf-8-sig')) if r['internal_hero']=='Anti-Mage'}
roads=pd.read_csv(base/'pilot/entry/roads.csv')
lanes=['top','mid','bot']
geo=[roads[roads.lane==l] for l in lanes]
trees=[cKDTree(g[['x','y']]) for g in geo]
arc=[g.arc.to_numpy()*128 for g in geo]
def progress(l,s,xy):
 return arc[l][trees[l].query(xy)[1]]*(1-2*s)
bases=[[(76.5,96.5),(153.5,173.5)],[(90,94),(162.5,158.5)],[(100,80),(177,156.5)]]
def game(f):
 k=f.stem;d=json.loads(f.read_bytes());players=d['players']
 s=next(i for i,p in enumerate(players) if p['heroId']==1)
 side=s//5;opp=1-side
 assert all(int(not p['isRadiant'])==i//5 for i,p in enumerate(players))
 if k in legacy:rank=legacy[k]
 else:
  meta=json.loads(f.with_suffix('.json').read_bytes())
  tier=next(p.get('rank_tier') or 0 for p in meta['players'] if p['hero_id']==1)//10
  rank={8:'冠绝',7:'超凡',6:'万古',5:'传奇'}.get(tier,'未知或其他')
 group=dict(match=k,rank=rank,original=int(k in legacy),slot=s,role=players[s]['position'])
 if group['role']!=1:return group,[],[]
 pos=np.array([p['p'] for p in d['positionTrack']],float).reshape(-1,10,2)+.5
 pvp={e['t'] for e in d['damageSeconds'] if min(e['a'],e['v'])>=0 and max(e['a'],e['v'])<10 and e['a']//5!=e['v']//5 and e['d']>0 and not e.get('u') and s in (e['a'],e['v'])}
 frames={};changes=defaultdict(list);logs=[];gold=[]
 for row in gzip.open(f.with_suffix('.gz'),'rt'):
  if row.startswith('P '):
   a=np.fromstring(row[2:],sep=' ')
   frames[int(a[0])]={int(u[0]):(int(u[1]),int(u[2]),(u[3],u[4]),u[5],u[6]) for u in a[1:].reshape(-1,8)}
   continue
  z=row.split();t=float(z[1]);q=int(t)
  if z[0]=='D':changes[q].append((t,int(z[6]),0,0,(float(z[4]),float(z[5])),int(z[3]=='false')))
  elif z[0]=='U' and int(z[3])>int(z[4])>0:
   changes[q].append((t,int(z[2]),int(z[4]),int(z[3])-int(z[4]),(float(z[6]),float(z[7])),None))
  elif z[0]=='G' and int(z[2])==s and int(z[3]) in (13,14):gold.append((t,int(z[3]),int(z[4])))
  elif z[0]=='A' and 490<t<995 and 0<=int(z[2])<10 and int(z[6])>0 and int('badguys' in z[4])!=int(z[2])//5:
   logs.append((t,int(z[2]),z[3]=='false' and z[5].startswith('npc_dota_hero_'),int(z[6]),int(z[7])))
 # Assign only units actually leaving their spawn site, guarding against reused entity IDs.
 ids=defaultdict(set);tracker={};history=defaultdict(lambda:defaultdict(list))
 for w in range(480,962,30):
  for i,(l,b,xy,h,m) in frames[w+1].items():
   if math.dist(xy,bases[l][b])>6 or i not in frames[w+6]:continue
   if math.dist(frames[w+6][i][2],bases[l][b])<5:continue
   key=(w,l,b);ids[key].add(i)
   for t in range(w,min(w+105,1029)):
    u=frames[t].get(i)
    if not u and t==w:continue
    if not u or u[:2]!=(l,b):break
    tracker[t,i]=key;history[key][t].append((i,u[2],u[3]))
 hits=defaultdict(list);used=set();matched=unique=total=0;loss=0
 nearbyhits=set();presence=set()
 for (w,l,b),track in history.items():
  if b!=side:continue
  for u,units in track.items():
   if u<w+4:continue
   if any(math.dist(y,pos[u,j])*128<=1200 for j in range(opp*5,opp*5+5) for i,y,hp in units):
    presence.add((w,l,b));break
 for t,p,bod,amt,hp in sorted(logs):
  tm=int(t);tar=1-p//5;opts=[]
  if tar==side and bod:
   for i,u in frames[tm].items():
    if u[1]==side and (tm,i) in tracker and math.dist(u[2],pos[tm,p])*128<=1100:
     nearbyhits.add(tracker[tm,i])
  if 550<=t<950:total+=1
  for ch in changes[tm]+changes[tm+1]:
   et,i,left,v,xy,team=ch
   if left!=hp or not -.002<=et-t<=.136 or (team!=None and team!=tar) or ch in used:continue
   unit=frames[tm].get(i)
   if not unit or unit[1]!=tar or math.dist(xy,unit[2])>10:continue
   if hp and abs(v-amt)>max(3,.03*amt):continue
   dist=math.dist(pos[tm,p],xy)*128
   cost=abs(et-t-.0667)*100+min(dist/128,100)*.05*bod+abs(v-amt)*.02*(hp>0)
   opts.append((cost,ch,dist))
  if not opts:continue
  _,ch,dist=min(opts,key=lambda x:x[0]);used.add(ch);key=tracker.get((tm,ch[1]))
  if 550<=t<950:
   matched+=1;unique+=len(opts)==1;loss+=key is None
  if key:hits[key].append((t,p,bod,amt,hp,ch[4],dist,len(opts)))
 group.update(logged=total,matched=matched,unique=unique,unassigned=loss,nwave=0)
 kills={round(a[0],2) for ll in hits.values() for a in ll if a[1]==s and a[4]==0}
 paid=[tt for tt,r,g in gold if r==13 and 600<=tt<900 and g>0]
 group.update(paid=len(paid),confirmed=sum(any(abs(tt-kt)<.11 for kt in kills) for tt in paid))
 # First same-lane opposition within 600 world units for each allied cohort.
 clashes={}
 for key,track in history.items():
  w,l,b=key
  if b!=side:continue
  for t,units in track.items():
   if t<w+6:continue
   others=[u[2] for u in frames[t].values() if u[0]==l and u[1]==opp and u[3]>0]
   pairs=[(math.dist(x,y),x,y) for i,x,h in units if h>0 for y in others]
   if not pairs:continue
   z,x,y=min(pairs)
   if z*128<=600:
    clashes[key]=(t,((x[0]+y[0])/2,(x[1]+y[1])/2));break
 def complete(key):return len(ids[key])==4+int(key[0]%300==0)+int(key[0]>=900)
 def defenders(key):return [a for a in hits[key] if a[2] and a[6]<=1600]
 def heroHits(key):return [a for a in hits[key] if a[1]==s and a[2] and a[6]<=1600]
 def describe(key):
  w,l,_=key;act=defenders(key);first=act[0] if act else None
  prev=defenders((w-30,l,side));ps=set(a[1] for a in act)
  rec=dict(**group,spawn=w,lane=lanes[l],safe=int(l==2-2*side),full=int(complete(key)),members=len(ids[key]),respond=int(bool(act)),any_source=int(bool(hits[key])),direct_anyrange=int(any(a[2] for a in hits[key])),unique_response=int(any(a[-1]==1 for a in act)),near1000=int(any(a[6]<=1000 for a in act)),clear2=int(len(act)>=2),n_responders=len(ps),carry=int(any(players[x]['position']==1 for x in ps)),last_tick=max(history[key],default=w)-w)
  if first:
   rec.update(defender=first[1],respond_role=players[first[1]]['position'],delay_spawn=first[0]-w,def_x=(first[5][0]-128)*128,def_y=(first[5][1]-128)*128)
   if prev:rec['same_prev']=int(prev[0][1]==first[1])
   rec['hero_def']=players[first[1]]['heroName']
   rec['time_to_last']=act[-1][0]-first[0]
  rec['present']=int(key in presence)
  rec['broad']=int(bool(act) or key in nearbyhits)
  rec['prior']=int(bool(prev))
  for stride,name in [(0,'meet'),(30,'next')]:
   ix=(w+stride,l,side)
   if ix in clashes:
    tt,pt=clashes[ix]
    rec[name+'_time']=tt; rec[name+'_x']=(pt[0]-128)*128;rec[name+'_y']=(pt[1]-128)*128
    rec[name+'_arc']=progress(l,side,pt)
  if 'meet_time' in rec and 'next_time' in rec:
   rec['shift']=rec['next_arc']-rec['meet_arc'];rec['meet_gap']=rec['next_time']-rec['meet_time']
  if 'next_time' in rec:
   rec['early']=int(bool(act) and act[0][0]<rec['next_time'])
  return rec
 universe=[describe((w,l,side)) for w in range(540,871,30) for l in range(3)]
 group['nwave']=sum(a['full'] for a in universe if 570<=a['spawn']<=840)
 touches=sorted((a[0][0],key,a) for key in list(history) if key[2]==opp and (a:=heroHits(key)))
 events=[];paired=set()
 for t,key,aa in touches:
  if not 600<=t<900:continue
  w,l,_=key;xy=aa[0][5];tm=int(t)
  # Nearest allied wave member within 1,200 at the AM's first hit on a new enemy wave.
  pairs=[(math.dist(xy,u[2])*128,tracker[tm,i]) for i,u in frames[tm].items() if u[:2]==(l,side) and (tm,i) in tracker and u[3]>0]
  dist,ak=min(pairs,default=(1e5,None))
  rec=dict(**group,t=t,lane=lanes[l],target_wave=w,paireddist=dist,paired=0)
  events.append(rec)
  rec['status']='far' if dist>1200 else 'repeat' if ak in paired else 'incomplete' if not complete(ak) else 'ok'
  if rec['status']!='ok':continue
  paired.add(ak);rec.update(describe(ak));rec['paired']=1
  act=defenders(ak);ally=history[ak][tm]
  enemies=range(opp*5,opp*5+5)
  near=lambda j:math.dist(xy,pos[tm,j])*128
  sentry=min(near(j) for j in enemies)
  towers=[v for v in d['towers'] if ('badguys' in v['name'])==bool(opp) and v['name'].endswith('tower1_'+lanes[l])]
  tow=towers[0];alive=not any(b['building']=='npc_'+tow['name'] and b['time']<=t for b in d['buildingKills'])
  rel=progress(l,side,xy)-progress(l,side,(tow['x']+.5,tow['y']+.5))
  aend=aa[-1][0]
  rec.update(quiet=int(not any(tm-5<=e<=tm+30 for e in pvp)),shortquiet=int(not any(tm-3<=e<=tm+10 for e in pvp)),x=(xy[0]-128)*128,y=(xy[1]-128)*128,def_dist=sentry,rel=rel,tower=int(alive),ally_n=len(ally),ally_hp=sum(h for i,pt,h in ally),enemy_n=len(history[key][tm]),am_duration=aend-t,respond_after=int(any(t<=a[0]<=t+30 for a in act)),response30=int(any(t-5<=a[0]<=t+30 for a in act)),overlap=int(any(t-1<=a[0]<=aend+1 for a in act)))
  if act:
   rec['first_dt']=act[0][0]-t;rec['first_after_end']=act[0][0]-aend
   rec['from_hit']=math.dist(act[0][5],xy)*128
   rec['from_t1']=math.dist(act[0][5],(tow['x']+.5,tow['y']+.5))*128
   rec['am_dist_at_def']=math.dist(act[0][5],pos[int(act[0][0]),s])*128 if pos[int(act[0][0]),s,0]>0 else None
  rec['prior_known']=int(any(a[0]<t for a in defenders((ak[0]-30,l,side))))
  rec['quiet_at_hit']=int(not any(tm-5<=e<=tm for e in pvp))
  rec['quiet60']=int(not any(tm-5<=e<=tm+60 for e in pvp))
  rec['clear5']=int(any(u[0]<=t+5 and u[4]==0 for u in aa))
  rec['hits5']=sum(u[0]<=t+5 for u in aa)
  rec['actual5']=sum(g for u,r,g in gold if t-.01<=u<t+5 and r==13)
  rec['late5']=int(any(t+5<a[0]<=t+35 for a in act))
  rec['pre5']=int(any(a[0]<=t+5 for a in act))
  rec['pre_hit']=int(bool(act) and act[0][0]<t)
  rec['later30']=int(any(t<a[0]<=t+30 for a in act))
  if 'next_time' in rec:rec['next_from_hit']=rec['next_time']-t
  follow=[tt for tt,b,_ in touches if tt>aend and b[1]==l and b[0]>w]
  rec['new_group']=int(any(tt<=aend+60 and tt>=aend+5 for tt in follow))
  rec['first_retouch']=next((tt-aend for tt in follow if aend+5<=tt<=aend+60),None)
  if follow and follow[0]<=aend+60:
   rec['gap']=follow[0]-aend
   rec['jungle_gap']=sum(g for u,r,g in gold if aend<u<follow[0] and r==14)
  rec['back60']=int('gap' in rec)
  rec['jungle30']=sum(g for u,r,g in gold if t<=u<t+30 and r==14)
  rec['lane30']=sum(g for u,r,g in gold if t<=u<t+30 and r==13)
  rec['jungle60']=sum(g for u,r,g in gold if t<=u<t+60 and r==14)
 return group,universe,events
def run():
 results=[]
 for f in sorted(cache.glob("*.state")):
  path=cache/(f.stem+'.obs')
  if not path.exists() or path.stat().st_mtime<Path(__file__).stat().st_mtime:
   result=game(f);path.write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
  results.append(json.loads(path.read_bytes()))
 for j,name in enumerate(['matches','waves','touches']):
  x=pd.DataFrame([r for q in results for r in ([q[0]] if not j else q[j])])
  x.to_csv(here/(name+'.csv'),index=False,float_format="%.4f",encoding='utf-8-sig')
  if j==0:print(x.groupby(['rank','role']).size(),x[['logged','matched','unique','unassigned','nwave']].sum())
  if j==1:print(x.groupby(['lane','safe']).agg(n=('match','size'),complete=('full','mean'),resp=('respond','mean'),source=('any_source','mean')))
  if j==2:print(x.groupby(['paired','quiet'],dropna=False).agg(n=('match','size'),resp=('respond','mean'),source=('any_source','mean')))
if __name__=='__main__':run()

