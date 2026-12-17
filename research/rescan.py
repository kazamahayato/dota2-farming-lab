from hp_data import *
O=Path('pilot/rescan');O.mkdir(exist_ok=True)
def save(x,name):x.to_csv(O/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.5f')
def convert(r):
 k=int(r['match']);s=int(r['slot']);side=s//5
 f=frames(k);n=1510
 m=json.load(open(f'local/games/{k}.json','rb'));st=m['players'][s]['stats']
 pos=herotrack(k);heroes=np.array([pos(t) for t in range(n)])
 cc=camps+.5
 rr={f'{x}:{y}':i for i,(x,y) in enumerate(camps)}
 lives=np.zeros((n,len(camps)),int)
 for l in Path(f'local/life/{k}.txt').read_text().splitlines():
  a=l.split()
  if a[-1]=='mud_golem_split':continue
  lives[math.ceil(float(a[3])):math.ceil(float(a[4]) or n),rr[a[1]+':'+a[2]]]+=1
 d=pd.DataFrame(index=np.arange(n))
 d['t']=np.arange(n);d['match']=k;d['hero']=r['hero'];d['group']=r['group'];d['side']=side
 p=heroes[:,s,:];alive=p[:,0]>0;d['alive']=alive
 d['x']=p[:,0];d['y']=p[:,1]
 d['move']=np.r_[norm(np.diff(p,axis=0)),np.nan]
 d.loc[~(alive&np.roll(alive,-1)),'move']=np.nan
 d['nw']=[st['networthPerMinute'][i//60] for i in range(n)]
 dist=norm(heroes-p[:,None,:]);dist[heroes[:,:,0]<0]=200;dist[:,s]=200
 ally=(np.arange(10)//5)==side;d['mate']=dist[:,ally].min(axis=1);d['foe']=dist[:,~ally].min(axis=1)
 dm=norm(p[:,None,:]-cc)
 d['empty']=lives[np.arange(n),dm.argmin(axis=1)]==0
 d['camp']=dm.min(axis=1)
 dm[lives==0]=200
 d['wild']=dm.min(axis=1);d['available']=(dm<=20).sum(axis=1)
 d['lane']=[min(norm(z[z[:,2]!=side,3:5]-p[i]),default=200) for i,z in enumerate(f[:n])]
 d['near']=d[['wild','lane']].min(axis=1)
 e=np.zeros((n,16),float)
 for z in pvp(m):
  if 0<=z['t']<n:
   if s in (z['a'],z['v']):e[int(z['t']),0]=1
   elif (z['a']//5==side or z['v']//5==side):e[int(z['t']),1]=1
 for z in rows(f'local/games/{k}.csv'):
  t=int(float(z['t']));i=int(z['reason']);g=int(z['gold'])
  if i in (13,14) and g>0 and 0<=t<n and int(z['slot'])==s:e[t,i-11]+=g
 for line in Path(f'local/transition/{k}.txt').read_text().splitlines():
  if not line.startswith('A '):continue
  a=line.split();t=math.floor(float(a[1]));slot=int(a[2]);j=int('neutral_' in a[5])
  if t<0 or t>=n or not (0<=slot<10):continue
  if not j and ('goodguys' in a[5])!=(slot>=5):continue
  if slot==s and a[4]=='false' and a[6].startswith('npc_dota_hero_'):
   if a[3]=='false' and int(a[7])>0:
    e[t,4+j]+=1;e[t,8+j]+=int(a[7])
   if a[3]=='true':e[t,6+j]+=1
  if slot!=s and slot//5==side and dist[t,slot]<=12 and a[3]=='false':e[t,10+j]=1
  if slot==s and a[3]=='true' and (a[4]=='true' or not a[6].startswith('npc_dota_hero_')):e[t,12+j]+=1
 for j,name in enumerate('pvp team lane_gold wild_gold lane_hit wild_hit lane_lh wild_lh lane_dmg wild_dmg mate_lane mate_wild proxy_lane proxy_wild'.split()):d[name]=e[:,j]
 d['gold']=d.lane_gold+d.wild_gold;d['lh']=d.lane_lh+d.wild_lh;d['hit']=(d.lane_hit+d.wild_hit)>0
 d['proxy']=d.proxy_lane+d.proxy_wild
 return d
if __name__=='__main__':
 a=pd.concat([convert(r) for r in games],ignore_index=True)
 a.to_csv(O/'seconds.csv.gz',compression='gzip',index=False,float_format='%.4f')
 print(a.shape)
