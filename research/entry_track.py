from entry import *
a=pd.read_csv(F/'outcomes.csv')
a=a[a.middist==1].copy()
for k,b in a.groupby('match'):
 s=int(next(r['slot'] for r in games if int(r['match'])==k))
 cr=gzip.open(f'local/creeps/{k}.gz','rt').read().splitlines()
 f=[];ill=set()
 for l in Path(f'local/transition/{k}.txt').read_text().splitlines():
  z=l.split()
  if z[0]=='P':f.append([float(z[1]),float(z[2+2*s]),float(z[3+2*s])])
  elif int(z[2])==s and z[3]=='true' and (z[4]=='true' or not z[6].startswith('npc_dota_hero_')):ill.add(float(z[1]))
 f=np.array(f)
 deaths=defaultdict(list)
 for l in Path(f'local/deaths/{k}.txt').read_text().splitlines():
  z=l.split()
  if z[0]=='D' and (z[3]=='true')==(s>=5):deaths[float(z[4]),float(z[5])].append((float(z[1]),int(z[6])))
 lh=[]
 for v in K[K.match==k].itertuples():
  idxs=[idx for t,idx in deaths[v.x,v.y] if -.0021<=t-v.t<=.1351]
  if len(idxs)==1 and v.t not in ill and norm(f[f[:,0].searchsorted(v.t,side='right')-1,1:]-[v.x,v.y])<=10:lh.append((v.t,idxs[0],v.x,v.y))
 for i,r in b.iterrows():
  u=decode(cr[r.sec]);u=u[(u[:,2]!=r.side)&(u[:,1]==lanes.index(r.lane))]
  pack=set(u[norm(u[:,3:]-[r.ex,r.ey])<=8,0])
  a.loc[i,'ids']=' '.join(map(str,sorted(map(int,pack))))
  a.loc[i,'n0']=len(pack)
  at={0:pack.copy()}
  for j in range(1,31):
   e=decode(cr[r.sec+j]);eg=e[(e[:,2]!=r.side)&(e[:,1]==lanes.index(r.lane))]
   pack=pack.intersection(eg[:,0]);at[j]=pack
   if j in [5,10,15,20,25,30]:a.loc[i,'n'+str(j)]=len(pack)
   hg=f[f[:,0].searchsorted(r.sec+j,side='right')-1,1:]
   if pack and hg.min()>0:
    loc=eg[np.isin(eg[:,0],list(pack)),3:]
    a.loc[i,'dist'+str(j)]=min(norm(loc-hg))
    if j in [5,10,15,20,25,30]:
     a.loc[i,'wave_x'+str(j)],a.loc[i,'wave_y'+str(j)]=np.median(loc,axis=0)
     a.loc[i,'hero_x'+str(j)],a.loc[i,'hero_y'+str(j)]=hg
  hits=[(t,idx,x,y) for t,idx,x,y in lh if r.sec<t<=r.sec+30 and idx in at[max(0,math.ceil(t-r.sec)-1)]]
  after=[w for w in hits if w[0]-r.sec>r.jtime]
  a.loc[i,'got']=len(hits);a.loc[i,'got_after']=len(after)
  a.loc[i,'recover']=int(len(after)>0)
  a.loc[i,'got_any']=int(len(hits)>0)
  a.loc[i,'first_orig']=int(any(abs(t-r.sec-r.next_time)<.001 for t,idx,x,y in after))
  if after:
   t,idx,x,y=after[0]
   a.loc[i,'orig_time']=t-r.sec;a.loc[i,'orig_x']=x;a.loc[i,'orig_y']=y
   a.loc[i,'shift_d']=norm(np.array([x,y])-[r.ex,r.ey])
export(a,'tracked')
print(a.groupby('group')[['n0','n10','n15','n20','got_any','got','got_after','recover','first_orig']].mean().round(3).to_string())
print(a[a.live12==1].groupby('group')[['n0','n10','n15','n20','got_any','got','got_after','recover','first_orig']].mean().round(3).to_string())
print(a.groupby('group')[['live12','got_any','recover','first_orig','complete30']].sum())
print(a[(a.group.isin(['冠绝','传奇']))&a.live12.eq(1)].groupby(['group','hero'])[['live12','recover','complete30']].sum())
print(a[a.sec.isin([1059,1212])][['match','ids','n0','n10','n20','got','orig_time']])
