from laststep import *
u=pd.read_csv(D/'cleanup_review.csv')
data=[]
for r in games:
 k=int(r['match']);s=int(r['slot']);pos=herotrack(k)
 for v in u[u.match==k].itertuples(index=False):
  w=y[(y.match==k)&(y.t==v.t)].iloc[0];m=np.array([w.x,w.y])
  ds=np.array([norm(pos(v.t+i/5)[s]-m) for i in range(31)])
  a=v._asdict();a.update(out3=int(ds[15]>6),ever3=int(ds[:16].max()>6),sustain=int(ds[15:].min()>6),clear_low=int(v.left==0 and v.low>0))
  data.append(a)
z=pd.DataFrame(data);out(z,'departure')
for sub in [z,z[z.left==0],z[z.clear_low==1],z[z.rad<=6]]:
 print(sub.groupby('group').agg(n=('t','size'),out3=('out3','sum'),ever3=('ever3','sum'),sustain=('sustain','sum'),den2=('den2','sum')))
print(z[z.clear_low==1].groupby(['group','den2']).agg(n=('t','size'),out3=('out3','sum'),hit=('hit','median'),exit=('exit6','median')))
