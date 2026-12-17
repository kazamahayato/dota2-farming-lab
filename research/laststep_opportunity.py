from laststep import *
z=pd.read_csv(D/'cleanup.csv');f=pd.read_csv(D/'detail.csv')
att=pd.read_csv(H/'attacks.csv').query('own==1 and direct==1 and friend==1 and left==0')
res=[]
for r in games:
 k=int(r['match']);s=int(r['slot']);pos=herotrack(k);w=att[att.match==k]
 for v in z[z.match.eq(k)].itertuples():
  row=v._asdict();a=f[(f.match==k)&(f.t==v.t)].iloc[0]
  row.pop('Index')
  row.update(pre=sum(norm(pos(b)[s]-[a.x,a.y])<=9 for b in w.t if v.start<=b<=v.t+.1),den3=int(v.deny<=3),den2=int(v.deny<=2),low_near=int(v.low>0))
  res.append(row)
u=pd.DataFrame(res);out(u,'cleanup_review')
for v in [u,u[u.low>0],u[(u.low>0)&(u.left==0)],u[(u.left==0)],u[u.denied==0],u[u.initial.eq(4)&~u.siege]]:
 print(v.groupby('group').agg(n=('t','size'),den3=('den3','sum'),den2=('den2','sum'),pre=('pre','sum'),den=('denied','sum'),exit3=('early','sum'),clear=('duration','median'),hit=('hit','median'),stay=('stay','median'),exit=('exit6','median')).round(2))
print(u[u.group.isin(['传奇','冠绝'])].groupby(['group','hero']).agg(n=('t','size'),duration=('duration','median'),wave=('wave','median'),early=('early','mean'),hit=('hit','median'),den=('denied','sum'),pre=('pre','sum')).round(2))
print(u.query('group=="传奇" and denied==1')[['t','deny','den2','low','left','early','still','hit']])
print(u.groupby('group').exit6.count())
