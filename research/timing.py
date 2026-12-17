from checks import *
a=pd.read_csv(O/'validated.csv')
L=[]
for r in M.itertuples():
 t=sorted(float(z[1]) for line in Path(f'local/deaths/{r.match}.txt').read_text().splitlines() for z in [line.split()] if z[0]=='K' and int(z[2])==r.slot and ('goodguys' in z[3])==(r.slot>=5))
 for j in [0,600]:
  x=np.array([v for v in t if j<=v<j+600]);y=np.diff(x);u=np.diff(np.unique(x))
  L.append(dict(match=r.match,start=j,all1=np.mean(y<=1.001),ties=sum(y==0),p1=np.mean(u<=1.001),p08=np.mean(u<=.801),p12=np.mean(u<=1.201),time25=np.quantile(u,.25),n=len(u)))
v=a.drop(columns='start').merge(pd.DataFrame(L),on='match');v['intervals']=v['n'];save(v[['match','person','hero','group','start','intervals','ties','p08','p1','p12','all1','time25']],'kill_timing')
for j,b in v.groupby('start'):
 print(j,b.groupby('group')[['all1','p1','p08','p12','time25']].median().loc[G],b.ties.sum())
 print(b.pivot_table(index='hero',columns='group',values='p1',aggfunc='median')[G])
 print('LOO',np.round(np.percentile([rho(b[b.person!=p],'p1') for p in b.person.unique()],[0,100]),3))
 if j: print('adjust',rho(b,'p1'),rho(b[b['rank']<4],'p1'),rho(b[b['rank']<4],'p1',['kills','income10']))
print(pd.read_csv(O/'clusters.csv').query('mode=="space"').rho.abs().max())


