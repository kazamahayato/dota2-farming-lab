from entry import *
from bisect import bisect_right
def records():
 a=pd.read_csv(F/'tracked.csv')
 a=a[(a.middist==1)&a.group.isin(['冠绝','传奇'])]
 out=[]
 for k,b in a.groupby('match'):
  s=int(next(r['slot'] for r in games if int(r['match'])==k))
  cr=gzip.open(f'local/creeps/{k}.gz','rt').read().splitlines()
  f=np.array([np.array(line.split()[1:],float) for line in Path(f'local/transition/{k}.txt').read_text().splitlines() if line.startswith('P ')])
  lives=defaultdict(list)
  for line in Path(f'local/life/{k}.txt').read_text().splitlines():
   w=line.split()
   if w[-1]!='mud_golem_split':lives[w[1]+':'+w[2]].append([float(w[3]),float(w[4]) or 1e5])
  for r in b.itertuples():
   frames=[];x,y=(float(z)+.5 for z in (r.choice if r.live12 else r.camp).split(':'))
   pack=set(map(int,str(r.ids).split()))
   for q in range(r.sec,r.sec+31):
    enemies=decode(cr[q])
    pack.intersection_update(enemies[(enemies[:,2]!=r.side)&(enemies[:,1]==lanes.index(r.lane)),0])
    units=[[round(i,1),round(j,1),int(team==r.side),int(idx in pack)] for idx,_,team,i,j in enemies]
    heroes=f[f[:,0].searchsorted(q,side='right')-1,1:].reshape(-1,2).round(2)
    pos=heroes[s].tolist()
    others=[[i,j,int(idx//5==r.side)] for idx,(i,j) in enumerate(heroes) if idx!=s and i>0]
    alive=[sum(start<=q<end for start,end in lives[':'.join(map(str,c))]) for c in camps]
    frames.append([pos,units,others,alive])
   out.append(dict(k=k,hero=r.hero,g=r.group,clock=r.time[:5],got=int(r.got_after),x=x,y=y,sec=r.sec,prev=[r.lx,r.ly],near=round(r.near,1),start=round(r.delay,1) if r.live12 else None,kill=round(r.jtime,1) if r.live12 and r.jtime<=30 else None,end=round(r.next_time,1) if r.complete30 else None,pt=[r.next_x,r.next_y] if r.complete30 else None,frames=frames))
 assert len(out)==319
 return out
if __name__=='__main__':
 roads=[u[['x','y']].values.round(1).tolist() for _,u in pd.read_csv(F/'roads.csv').groupby('lane')]
 data=dict(a=records(),camps=(camps+.5).tolist(),roads=roads)
 (F/'地图.html').write_text(Path('entry_view.html').read_text(encoding='utf-8-sig').replace('__DATA__',json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'))),encoding='utf8')

