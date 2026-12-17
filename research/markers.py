"""Full-game resource markers. Coordinates are replay cells."""
from units import D,O
from study import positions
import csv,json,math,gzip,base64,sys
from pathlib import Path
from collections import defaultdict
R=Path('pilot/resources')
R.mkdir(exist_ok=True)
def read(path):
 with open(path,encoding='utf-8-sig') as f:yield from csv.DictReader(f)
camps=[(int(r['x']),int(r['y'])) for r in read('camps.csv')]
def clashes(units,reach=6,radius=8):
 # closest pair anchors a local encounter. Consume each nearby unit once.
 a,b=units
 pairs=[]
 for x,y,j in a:
  for u,v,k in b:
   d=(x-u)**2+(y-v)**2
   if d<=reach**2:pairs.append((d,(x+u)/2,(y+v)/2,j,k))
 used=set()
 for d,x,y,j,k in sorted(pairs):
  if j in used or k in used:continue
  counts=[]
  for team in units:
   n=0
   for u,v,l in team:
    if l not in used and (u-x)**2+(v-y)**2<=radius**2:
     used.add(l);n+=1
   counts.append(n)
  assert min(counts)>0
  yield int(x) if x.is_integer() else x,int(y) if y.is_integer() else y,*counts
def visits(events):
 prev={};rows=[]
 for t,s,c,g in sorted(events):
  r=prev.get((s,c))
  if r is None or t-r[1]>8:
   r=[t,t,s,c,0,0];prev[s,c]=r;rows.append(r)
  r[1]=t;r[4]+=g;r[5]+=1
 return rows
def run():
 games=list(read('pilot/matches.csv'))
 farm=defaultdict(list);miss=0
 for r in read('pilot/farm.csv'):
  if r['source']!='14':continue
  if not r['camp_x']:miss+=1;continue
  c=camps.index((int(r['camp_x']),int(r['camp_y'])))
  farm[r['match']].append((float(r['t']),int(r['slot']),c,int(r['gold'])))
 packed=[];stats=[]
 for game in games:
  k=game['match'];slot=int(game['slot']);side=slot//5
  m=json.loads((D/f'{k}.json').read_bytes())
  track=positions(m);n=m['durationSeconds']
  vs=visits(farm[k]);frames=[];total=0;near=0;units=0;blocks=[]
  for e in m.get('spawnBlocks') or []:
   pt=(e['campX'],e['campY'])
   if pt in camps:blocks.append([int(e['time']),camps.index(pt)])
  with (R/f'{k}_jungle.csv').open('w',newline='') as f:
   w=csv.writer(f);w.writerow('start end slot ally camp x y gold events'.split())
   for a,b,s,c,g,count in vs:w.writerow([a,b,s,int(s//5==side),c,*camps[c],g,count])
  with (R/f'{k}_lane.csv').open('w',newline='') as f,gzip.open(O/f'{k}.gz','rt') as inp:
   w=csv.writer(f);w.writerow('second lane x y ally enemy enemy_per_ally target_distance other_allies_near enemies_near'.split())
   for line in inp:
    nums=list(map(int,line.split()));t=nums[0];assert t==len(frames)
    lanes=[[[],[]] for _ in range(3)];marks=[];pts=track[t]
    it=iter(nums[1:]);assert (len(nums)-1)%5==0
    for j,l,s,x,y in zip(it,it,it,it,it):
     lanes[l][s^side].append((x,y,j));units+=1
    for l,groups in enumerate(lanes):
     for x,y,a,b in clashes(groups):
      marks.append([l,x,y,a,b]);total+=1
      dist=round(math.dist(pts[slot],(x,y)),2) if pts[slot] else ''
      around=[i for i,p in enumerate(pts) if i!=slot and p and math.dist(p,(x,y))<=10]
      friends=sum(i//5==side for i in around)
      near+=int(dist!='' and dist<=10)
      w.writerow([t,['top','mid','bot'][l],x,y,a,b,round(b/a,3),dist,friends,len(around)-friends])
    frames.append([pts,marks])
  assert len(frames)==n and total and vs
  stats.append([k,n,units,total,near,len(vs),sum(v[2]==slot for v in vs),len(blocks)])
  data=[slot,[p['heroName'] for p in m['players']],frames,vs,blocks]
  encoded=base64.b64encode(gzip.compress(json.dumps(data,separators=(',',':')).encode(),compresslevel=3)).decode()
  packed.append([game['hero']+' · '+game['group']+' · '+k,encoded])
 with (R/'index.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow('match seconds unit_samples lane_markers target_near jungle_visits target_visits blocks'.split());w.writerows(stats)
 print(len(stats),[sum(col) for col in list(zip(*stats))[1:]],'unmapped',miss)
 (R/'map.html').write_text(Path('map.template.html').read_text(encoding='utf8').replace('__DATA__',json.dumps([camps,packed],ensure_ascii=False)),encoding='utf8')
if __name__=='__main__':run()
