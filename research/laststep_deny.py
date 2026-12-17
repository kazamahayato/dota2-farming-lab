from laststep import *
f=pd.read_csv(D/'detail.csv');att=pd.read_csv(H/'attacks.csv').query('own==1 and direct==1')
rows=[]
for r in games:
 k=int(r['match']);s=int(r['slot']);pos=herotrack(k);log=att[att.match==k]
 kills=set()
 for line in Path(f'local/transition/{k}.txt').read_text().splitlines():
  u=line.split()
  if u[0]=='A' and int(u[2])==s and u[3:5]==['true','false'] and 'neutral_' not in u[5] and ('goodguys' in u[5])==(s<5) and u[6].startswith('npc_dota_hero_'):kills.add(float(u[1]))
 for v in f[f.match==k].itertuples(index=False):
  t=v.t;w=log[(log.t>t+.1)&(log.t<t+max(5,v.first_to_hit))]
  hits=[x.t-t for x in w.itertuples() if norm(pos(x.t)[s]-[v.x,v.y])<=9]
  den=[b-t for b in kills if t+.1<b<t+max(5,v.first_to_hit) and norm(pos(b)[s]-[v.x,v.y])<=9]
  rows.append(dict(match=k,t=t,group=v.group,d=int(min(den,default=1e3)<v.first_to_hit-.001),den3=int(min(den,default=1e3)<=3),den5=int(min(den,default=1e3)<=5),hit3=int(min(hits,default=1e3)<=3),hit5=int(min(hits,default=1e3)<=5)))
a=pd.DataFrame(rows);print(a.groupby('group').sum(numeric_only=True))
print(f.merge(a).query('d!=denied')[['group','match','t','d','denied']]);out(a,'denies')
z=[]
for idx,b in [('all',f),('no_more',f[f.continued==0]),('10to20',f[f.target.between(10,20)]),('both',f[f.target.between(10,20)&(f.continued==0)]),('closest_clean',f[(f.closest==1)&(f.continued==0)]),('<=22_clean',f[(f.target<=22)&(f.continued==0)]),('<=18_clean',f[(f.target<=18)&(f.continued==0)])]:
 c=b.groupby('group').agg(n=('t','size'),games=('match','nunique'),target=('target','median'),hit=('first_to_hit','median'),before=('before','median'),back=('back','mean'))
 c['game_time']=b.groupby(['match','group']).first_to_hit.median().groupby('group').median();c['id']=idx;z.append(c.reset_index())
z=pd.concat(z);out(z,'comparison');print(z[z.group.isin(['传奇','冠绝'])].round(2).to_string(index=False))
