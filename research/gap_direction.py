from gapcheck import *
rows2=[]
for k,x in d[d.clear].groupby('match'):
 slot=int(next(r['slot'] for r in games if int(r['match'])==k))
 lines=Path(f'local/transition/{k}.txt').read_text().splitlines()
 pts=np.array([[float(z[1]),float(z[2+slot*2]),float(z[3+slot*2])] for l in lines if l.startswith('P ') for z in [l.split()]])
 for r in x.itertuples():
  for leg,u,v,w in [('out',r.pre_last,r.j_first,[r.camp_x,r.camp_y]),('back',r.j_last,r.post_first,[r.x1,r.y1])]:
   xy=pts[(pts[:,0]>=u)&(pts[:,0]<v)]
   if len(xy)<2:continue
   dist=norm(xy[:,1:]-w)
   z=dict(cycle=r.cycle,match=k,hero=r.hero,group=r.group,leg=leg,pvp=r.pvp,start=dist[0],duration=v-u,seconds=v-u,dt_end=r.gap)
   for t in (2,4,6):
    j=np.searchsorted(xy[:,0],u+t,side='right')-1
    lengths=norm(np.diff(xy[:j+1,1:],axis=0))
    z['gain'+str(t)]=dist[0]-dist[j]
    z['path'+str(t)]=lengths.sum()
    z['ratio'+str(t)]=(dist[0]-dist[j])/lengths.sum() if lengths.sum()>0 else 0
    z['jump'+str(t)]=int(any(lengths>3))
   rows2.append(z)
steps=pd.DataFrame(rows2);write(steps,'direction')
b=steps[(steps.group.isin(pair))&(steps.start>=10)&(steps.seconds>=4)]
print(b.groupby(['group','leg','pvp'])[['start','path4','gain4','ratio4']].median().round(2));print(b.groupby(['group','leg','pvp']).size())
print(b[b.jump4==0].groupby(['group','leg'])[['path4','gain4','ratio4']].median())
print(b.groupby(['hero','group'])[['gain4','path4','ratio4']].median())
