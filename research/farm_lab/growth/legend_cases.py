from legend_windows import *
from blind_route import *
def visits(a,t):
 k=a['K']
 k=k[(k.t>t)&(k.t<=t+40)&k.inf.isin(['idota_unknown','iitem_bfury'])&k.name.str.contains('neutral_|goodguys')]
 v=[]
 for r in k.itertuples():
  n='neutral_' in r.name
  if not v or n!=v[-1][0] or math.hypot(r.x-v[-1][1],r.y-v[-1][2])>900 or r.t-v[-1][-1]>10:
   v.append([n,r.x,r.y,r.t,r.t])
  v[-1][-1]=r.t
 return v
def cases():
 for path in sorted(cache.glob('*.lite')):
  m=path.stem
  if rank(m)!='传奇':continue
  starts=[t for l,r in windows(m) for t in range(l,r-39,40)]
  if starts:yield m,starts
if __name__=='__main__':
 for m,ts in cases():
  a=data(m)
  for t in ts:print(m,t,' '.join((site(x,y) if n else 'L')+str(round(s-t)) for n,x,y,s,e in visits(a,t)))
