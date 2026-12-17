from queue_games import *
from study import write,positions,pvp
import csv,math,statistics as st,datetime
from scipy.optimize import linear_sum_assignment
R=Path('pilot');R.mkdir(exist_ok=True)
names={1:'敌法师',145:'凯',114:'齐天大圣'}
tiers={0:'职业',8:'冠绝',7:'超凡',6:'万古',5:'传奇'}
def choose():
 a=options()
 for h,k in pros():
  if h in H:a[0,h].append(k)
 groups=[(i,h) for h in H for i in tiers for j in range(3)]
 ids=sorted([int(f.stem) for f in D.glob('*.json')],reverse=True)
 cost=[[j if k in a[g] and role(k,g[1])==1 else 99999 for j,k in enumerate(ids)] for g in groups]
 rows,cols=linear_sum_assignment(cost)
 return [(*groups[r],ids[c]) for r,c in zip(rows,cols) if cost[r][c]<99999]
camps=[(int(x['x']),int(x['y'])) for x in csv.DictReader(open('camps.csv'))]
def analyze(i,h,k):
 m=json.loads(file(k,'json').read_bytes());d=get(k,'')
 idx=next(j for j,p in enumerate(m['players']) if p['heroId']==h)
 p=next(p for p in d['players'] if p['hero_id']==h)
 assert (not i or p['rank_tier']//10==i) and d['patch']==61 and int(m['id'])==k
 assert m['players'][idx]['position']==1 and abs(d['duration']-m['durationSeconds'])<5
 track=positions(m);end=min(1800,m['durationSeconds'])
 assert all(t in track for t in range(600,end))
 base=dict(hero=names[h],group=tiers[i],match=k)
 gl=[];hits=pvp(m);blocks={(round(e['time']),int(e['campX']),int(e['campY'])) for e in m.get('spawnBlocks') or []}
 for e in csv.DictReader(file(k,'csv').open()):
  t=float(e['t']);s=int(e['slot']);r=int(e['reason']);v=int(e['gold'])
  if not (0<=t<m['durationSeconds'] and r in (13,14) and v>0):continue
  pt=track.get(int(t),[None]*10)[s];camp=None
  if pt and r==14:
   c=min(camps,key=lambda c:math.dist(pt,c))
   if math.dist(pt,c)<=6:camp=c
  gl.append(dict(match=k,t=t,slot=s,target=int(s==idx),source=r,gold=v,x=pt[0] if pt else '',y=pt[1] if pt else '',camp_x=camp[0] if camp else '',camp_y=camp[1] if camp else ''))
 gl.sort(key=lambda x:x['t'])
 mine=[x for x in gl if x['target'] and 600<=x['t']<end]
 contact={e['t'] for e in hits if idx in (e['a'],e['v'])}
 quiet={t for t in range(600,end) if track[t][idx] and not any(u in contact for u in range(t-5,t+6))}
 fights=[]
 for f in m.get('teamfights') or []:
  a=int(f['startTime'])-10;b=math.ceil(f['endTime'])+4
  if not 600<=a+10<end:continue
  ev=[e for e in hits if a<=e['t']<b]
  ids={e[j] for e in ev for j in ['a','v']}
  if len(ids)<6 or min(sum(s//5==team for s in ids) for team in [0,1])<2:continue
  fights.append(dict(**base,post30_farm=sum(x['gold'] for x in gl if x['target'] and a+10<=x['t']<a+40) if a+40<=m['durationSeconds'] else '',start=a,end=b,players=len(ids),present=int(idx in ids),farm_gold=sum(x['gold'] for x in gl if x['target'] and a<=x['t']<b)))
 jg=[x for x in mine if x['source']==14];mapped=[x for x in jg if x['camp_x']!='']
 bins=defaultdict(list)
 for x in gl:
  if x['camp_x']!='':bins[int(x['t']//60)*60,x['camp_x'],x['camp_y']].append(x)
 resources=[]
 for (t,x,y),ev in bins.items():
  resources.append(dict(match=k,minute=t//60,x=x,y=y,blocked=int((t,x,y) in blocks),first=ev[0]['t'],last=ev[-1]['t'],gold=sum(z['gold'] for z in ev),target_gold=sum(z['gold'] for z in ev if z['target'])))
 gaps=[]
 for u,v in zip(mine,mine[1:]):
  dt=v['t']-u['t']
  if dt>=4 and all(t in quiet for t in range(int(u['t']),int(v['t'])+1)):gaps.append(dt)
 mins=(end-600)/60
 row=dict(**base,quiet_gap_s=round(st.median(gaps),2) if gaps else None,rank_code=p.get('rank_tier') if i else '',slot=idx,seconds=end-600,league=d.get('leagueid'),start_utc=datetime.datetime.fromtimestamp(d['start_time'],datetime.UTC).isoformat(),lane_gpm=round(sum(x['gold'] for x in mine if x['source']==13)/mins,1),neutral_gpm=round(sum(x['gold'] for x in jg)/mins,1),quiet_seconds=len(quiet),quiet_farm_gpm=round(sum(x['gold'] for x in mine if int(x['t']) in quiet)*60/len(quiet),1),neutral_events=len(jg),mapped=len(mapped),camps=len(set((x['camp_x'],x['camp_y']) for x in mapped)),windows=len(fights),contacts=sum(x['present'] for x in fights),raw=str(file(k,'raw')),url='https://www.opendota.com/matches/'+str(k))
 return row,gl,resources,fights
if __name__=='__main__':
 manifest=R/'selection.json'
 samples=json.loads(manifest.read_text()) if manifest.exists() else choose()
 assert len(set(k for i,h,k in samples))==45 and all(sum(x==i and y==h for x,y,k in samples)==3 for i in tiers for h in H)
 manifest.write_text(json.dumps(samples,indent=1))
 print(len(samples),Counter((i,h) for i,h,k in samples))
 rows=[];events=[];resources=[];fights=[]
 for sample in samples:
  r,g,c,f=analyze(*sample);rows.append(r);events+=g;resources+=c;fights+=f
 for name,data in [('matches',rows),('farm',events),('camp_minutes',resources),('fights',fights)]:write(R,name,data)
 summary=[]
 for h in names.values():
  for i in tiers.values():
   a=[r for r in rows if r['hero']==h and r['group']==i]
   if a:summary.append(dict(hero=h,group=i,n=len(a),**{j:round(st.median(r[j] for r in a),1) for j in ['lane_gpm','neutral_gpm','quiet_farm_gpm','quiet_gap_s','camps']},**{j:sum(r[j] for r in a) for j in ['contacts','windows']}))
 write(R,'summary',summary)
 print(len(events),len(resources),len(fights))
