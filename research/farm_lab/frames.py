"""Integer snapshots use only the last update at or before q. A handle includes the entity serial."""
from storage import *
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
camps=pd.read_csv(ROOT/'camps.csv')[['x','y']].values
def build(m):
 dest=CACHE/str(m)
 u=read(m,'U').drop_duplicates('handle').copy()
 assert (u.handle>0).all()
 lane=u.kind.isin(['L','S'])
 u['lane']=np.where(u.team==2,np.select([u.x<83,u.x<96],[0,1],2),np.select([u.x<158,u.x<170],[0,1],2))
 assert u[lane].groupby(['lane','team']).size().unstack().apply(lambda s:s.max()-s.min()).max()<=1
 u['type']=np.select([u.kind=='T',u.kind=='N',u.kind=='S',u.range>=450],[4,3,2,1],0)
 u.loc[~lane,'lane']=-1
 u['camp']=-1
 dist,ci=cKDTree(camps+.5).query(u[['x','y']].values)
 u['camp']=np.where((u.kind=='N')&(dist<5),ci,-1)
 u=u.set_index('handle')
 p=read(m,'P').sort_values(['handle','tick'])
 assert p.handle.isin(u.index).all()
 # Convert each update to its validity interval. Truncate at the first observed death or deletion.
 p['q']=np.ceil(p.t).astype('int32')
 p=p.drop_duplicates(['handle','q'],keep='last')
 ends=read(m,'D').groupby('handle').t.min().apply(np.ceil)
 to=p.groupby('handle').q.shift(-1).fillna(1380).values
 to=np.minimum(to,p.handle.map(ends).fillna(1380).values)
 keep=(p.q<to)&(p.life==0)&(p.hp>0)&(p.q<=1350)
 rep=np.minimum(to[keep],1351).astype(int)-p.q[keep].values
 z=p[keep].iloc[np.repeat(np.arange(keep.sum()),rep)].copy()
 z['q']+=np.arange(len(z))-np.repeat(np.cumsum(rep)-rep,rep)
 z=z.join(u[['team','type','lane','camp','t']].rename(columns={'t':'spawn'}),on='handle')
 z['side']=z.team-2
 z=z.sort_values(['q','lane','handle'])
 z.to_parquet(dest/'states.parquet',index=False)
 a=z[z.lane>=0]
 v=a[['handle','lane','side','x','y','hp','maxhp','type','spawn']].to_numpy(float)
 np.savez(dest/'lanes.npz',units=v,edges=np.cumsum(np.bincount(a.q,minlength=1351))[:-1])
 return v[::4]
def frames(m):
 with np.load(CACHE/str(m)/'lanes.npz') as z:return np.split(z['units'],z['edges'])
def roads(ref):
 rows=[]
 for i in range(3):
  xy=ref[ref[:,1]==i,3:5]
  k=np.round(xy.sum(1)).astype(int)
  bins=np.arange(*[(175,329),(182,321),(175,333)][i])
  d=pd.Series(xy[:,0]-xy[:,1]).groupby(k).median().reindex(bins).interpolate().bfill()
  x=gaussian_filter1d(d.values,2)
  pts=np.c_[bins+x,bins-x]/2
  arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
  rows.append(pd.DataFrame(dict(lane=i,x=pts[:,0],y=pts[:,1],arc=arc)))
 save(pd.concat(rows),'roads_train')
if __name__=='__main__':
 ref=[]
 for r in pd.read_csv(HERE/'manifest.csv').itertuples():
  x=build(r.match)
  if r.fold!=0 and r.directory=='dota_v7031':ref.append(x)
 roads(np.vstack(ref))
 print('roads fitted',len(ref))

