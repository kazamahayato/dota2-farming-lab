from entry import *
c=pd.read_csv(F/'choice.csv')
out=[]
for k,b in c.groupby('match'):
 s=int(next(r['slot'] for r in games if int(r['match'])==k))
 duration=json.load(open(f'local/games/{k}.json','rb'))['durationSeconds']
 gold=np.array([(float(z['t']),int(z['reason']),int(z['gold'])) for z in rows(f'local/games/{k}.csv') if int(z['slot'])==s and int(z['reason']) in [13,14] and int(z['gold'])>0])
 frames=[];ill=set()
 for line in Path(f'local/transition/{k}.txt').read_text().splitlines():
  a=line.split()
  if a[0]=='P':frames.append([float(a[1]),float(a[2+2*s]),float(a[3+2*s])]);continue
  if int(a[2])==s and a[3]=='true' and (a[4]=='true' or not a[6].startswith('npc_dota_hero_')):ill.add(float(a[1]))
 f=np.array(frames)
 def local(t,x,y):return t not in ill and norm(f[f[:,0].searchsorted(t,side='right')-1,1:]-[x,y])<=10
 lane=[r for r in K[K.match==k].sort_values('t').itertuples() if local(r.t,r.x,r.y)]
 neutral=[]
 for line in Path(f'local/waves/{k}.txt').read_text().splitlines():
  a=line.split()
  if a[0]=='W' and int(a[2])==s and local(float(a[1]),float(a[6])+.5,float(a[7])+.5):neutral.append((float(a[1]),a[4]+':'+a[5],int(a[8])))
 neutral.sort()
 for r in b.itertuples():
  q=r.sec;d=r._asdict()
  d['flow']=int(r.al_count==0 and r.closing>3)
  d['middist']=int(20<r.near<=60);d['high']=int(r.group=='冠绝')
  d['mate16']=int(r.mate<=16);d['opp16']=int(r.opp<=16)
  j=next((t for t,camp,g in neutral if r.live12 and t>=q+r.delay-.001 and camp==r.choice),np.inf)
  if np.isfinite(j):d['jtime']=j-q
  v=next((e for e in lane if e.t>j),None)
  if v:d.update(next_time=v.t-q,next_x=v.x,next_y=v.y,next_lane=v.lane)
  for w in [20,25,30,40]:
   if q+w>duration:continue
   d['complete'+str(w)]=int(bool(v and v.t<=q+w))
   d['same'+str(w)]=int(any(j<e.t<=q+w and e.lane==r.lane for e in lane))
   d['neutral'+str(w)]=int(j<=q+w)
   d['lane'+str(w)]=int(any(q<e.t<=q+w for e in lane))
   if w==30:
    d['local_lh']=sum(q<e.t<=q+w for e in lane)
    d['local_j']=sum(q<t<=q+w for t,camp,g in neutral)
    d['local_j_gold']=sum(g for t,camp,g in neutral if q<t<=q+w)
    for name,t0,t1 in [('pre',q-w,q),('post',q,q+w)]:
     for code,src in [(13,'lane'),(14,'j')]:
      d[name+'_'+src]=gold[(gold[:,0]>t0)&(gold[:,0]<=t1)&(gold[:,1]==code),2].sum()
     d[name+'_all']=d[name+'_lane']+d[name+'_j']
  out.append(d)
z=pd.DataFrame(out).drop(columns=['Index'])
export(z,'outcomes')
u=z[z.middist==1]
print(u.groupby('group')[['live12','neutral20','complete20','complete25','complete30','same30','lane30','local_lh','local_j','post_lane','post_j','post_all','pre_all']].mean().round(3).to_string())
print(u[u.live12==1].groupby('group')[['complete20','complete25','complete30','same30','post_lane','post_j','post_all','pre_all']].mean().round(3).to_string())
print(u.groupby('group')[['live12','neutral20','complete30','same30']].agg(['sum','count']).to_string())
print(u.groupby(['group','mate16']).live12.agg(['size','mean']))
