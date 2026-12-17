from meeting import *
b=pd.read_csv(B/'observed.csv')
cc=camps+.5
vis=[]
for k,v in b.groupby('match'):
 live=defaultdict(list)
 for line in Path(f'local/life/{k}.txt').read_text().splitlines():
  z=line.split()
  if z[-1]=='mud_golem_split':continue
  live[z[1]+':'+z[2]].append((float(z[3]),float(z[4]) or 1e6))
 for i,r in v.iterrows():
  alive=[sum(t<=r.next_sec<end for t,end in live[f'{x}:{y}']) for x,y in camps]
  vis.extend(alive)
  b.loc[i,'live']=','.join(map(str,alive))
  active=np.array(alive)>0
  if any(active):
   b.loc[i,'live_nearest']=min(norm(cc[active]-[r.nx,r.ny]))
  if pd.notna(r.bx):
   dr=norm(cc-[r.nx,r.ny]);db=norm(cc-[r.bx,r.by])
   b.loc[i,'switched']=int(dr.argmin()!=db.argmin())
   b.loc[i,'ref_nearest']=db.min()
   b.loc[i,'gain']=db.min()-dr.min()
   b.loc[i,'strong_switch']=int(dr.argmin()!=db.argmin() and db[dr.argmin()]-db.min()>=6 and dr[db.argmin()]-dr.min()>=6)
put(b,'mapdata')
dist=pd.read_csv(B/'camp_distances.csv')
dist['alive_at_next']=vis
assert len(dist)==28*len(b) and np.allclose(dist.groupby(['match','sec'],sort=False).distance.min(),b.nearest)
put(dist,'camp_distances')
print(b.groupby('stage').agg(n=('sec','size'),base=('ctrl','count'),sw=('switched','sum'),big=('strong_switch','sum'),gain=('gain','median'),alive=('live_nearest','median')))
print(b.groupby('group')[['nearest','live_nearest','gain']].median())
print(b[(b.match==9138853611)&(b.sec==1073)][['live','nearest','live_nearest']].to_string(index=False))
print(dist[(dist.match==9138853611)&(dist.sec==1073)].nsmallest(4,'distance').to_string(index=False))
print(b[b.interfere.eq(0)].groupby('stage').agg(n=('sec','size'),length=('length','median'),extra=('diff_shift','median'),gain=('gain','median')))
print(pd.read_csv(B/'validation.csv').groupby('stage').separation.agg(['size','median']))
