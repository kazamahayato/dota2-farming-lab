import csv,json,numpy as np
from pathlib import Path
from itertools import combinations
def rows(p):
 with open(p,encoding='utf-8-sig') as f:yield from csv.DictReader(f)
out=Path('pilot/spread');out.mkdir(exist_ok=True)
games=list(rows('pilot/matches.csv'))
groups=['职业','冠绝','超凡','万古','传奇']
def extract():
 a=[]
 for j,r in enumerate(games):
  m=json.loads(Path('local/games',r['match']+'.json').read_bytes())
  s=int(r['slot']);ix=[i for i in range(10) if i//5==s//5 and i!=s]
  n=m['durationSeconds'];p=np.array([z['p'] for z in m['positionTrack'][:n]]).reshape(n,10,2)
  assert [z['t'] for z in m['positionTrack'][:n]]==list(range(n))
  ok=(p[:,ix+[s]]>=0).all((1,2))
  d=np.min([np.linalg.norm(p[:,i]-p[:,k],axis=1) for i,k in combinations(ix,2)],axis=0)
  xy=p[:,s] if s<5 else 256-p[:,s]
  a.append(np.column_stack([np.full(n,j),np.arange(n),ok,d,xy,np.zeros((n,2))]))
 for e in rows('pilot/farm.csv'):
  if e['target']=='1':
   j=lookup[e['match']];a[j][int(float(e['t'])),int(e['source'])-7]+=int(e['gold'])
 return np.vstack(a)
lookup={r['match']:j for j,r in enumerate(games)}
if __name__=='__main__':
 a=extract();np.save(out/'seconds.npy',a)
 b=a[a[:,2]==1];print(len(a),len(b),np.percentile(b[:,3],[25,50,65,75,80,90]),b[:,4:6].min(0),b[:,4:6].max(0))
 for g in groups:
  c=b[np.isin(b[:,0],[j for j,r in enumerate(games) if r['group']==g])]
  print(g,[(t,len(q),round(q[:,6:].sum()*60/len(q))) for t in [12,16,20,24,28] for q in [c[c[:,3]>=t]]])
