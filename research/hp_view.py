from hp_data import *
def extract(k,b,att):
 s=int(next(r['slot'] for r in games if int(r['match'])==k))
 pos=herotrack(k)
 f=frames(k)
 changes=defaultdict(list)
 for l in hpfile(k):
  if l.startswith('U '):
   _,t,idx,old,new,_,x,y=l.split();changes[int(float(t))].append((float(t),int(idx),int(new)))
 for l in Path(f'local/deaths/{k}.txt').read_text().splitlines():
  if l.startswith('D '):
   z=l.split();changes[int(float(z[1]))].append((float(z[1]),int(z[6]),0))
 for v in b.itertuples():
  q=v.sec
  a=sorted(map(int,v.aids.split()));e=sorted(map(int,v.eids.split()))
  keys=a+e;init={int(x[0]):x for x in f[q] if x[0] in keys}
  pre={i:int(init[i][5]) for i in keys}
  for t,i,h in sorted(changes[q]):
   if t<v.hit_t-.002 and i in pre:pre[i]=h
  assert sum(pre[i] for i in a)==v.ahp_pre and sum(pre[i] for i in e)==v.ehp_pre
  alive=set(keys);frames0=[];events=[]
  for j in range(11):
   units={int(x[0]):x for x in f[q+j] if x[0] in alive and int(x[1])==lanes.index(v.lane) and x[2]==init[x[0]][2]}
   alive.intersection_update(units)
   hz=pos(q+j if j else v.hit_t)[s]
   frame=[[round(float(z),1) for z in hz]]
   for i in keys:
    if i not in units:frame.append(None);continue
    row=units[i];h=int(row[5]) if j else pre[i]
    frame.append([round(float(row[3]),1),round(float(row[4]),1),h] if h>0 else None)
   frames0.append(frame)
   if j==10:continue
   for hit in att[q+j]:
    if hit.idx in alive:
     events.append([round(hit.t-q,3),keys.index(hit.idx),hit.amount,int(hit.left),int(hit.n)])
  assert sum(x[2] for x in frames0[-1][1:len(a)+1] if x)-sum(x[2] for x in frames0[-1][len(a)+1:] if x)==v.net10
  assert sum(z[3]==0 and z[1]<len(a) for z in events)==v.deny_lh
  assert sum(z[3]==0 and z[1]>=len(a) for z in events)==v.attack_lh
  yield dict(k=k,g=v.group,h=v.hero,q=q,l={'top':'上路','mid':'中路','bot':'下路'}[v.lane],clock=v.time[:5],a=len(a),mx=[int(init[i][6]) for i in keys],ids=keys,pt=[v.x,v.y],frames=frames0,events=events,pre=int(v.net_pre),end=int(v.net10),deny=int(v.deny_lh),lh=int(v.attack_lh),next0=None if pd.isna(v.move) else [int(v.next_sec),round(v.move,1),round(v.next_x,1),round(v.next_y,1)])
if __name__=='__main__':
 b=pd.read_csv(H/'focus.csv',dtype={'aids':str,'eids':str})
 logs=pd.read_csv(H/'attacks.csv')
 look=defaultdict(lambda:defaultdict(list))
 for r in logs[(logs.direct==1)&(logs.own==1)&(logs.distance<=10)].sort_values('t').itertuples():
  look[r.match][int(r.t)].append(r)
 out=[item for k,v in b.groupby('match') for item in extract(k,v,look[k])]
 (H/'samples.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
 print(len(out))
