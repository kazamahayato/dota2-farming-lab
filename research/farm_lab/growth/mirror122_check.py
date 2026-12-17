from long_state import *
m='9149658284';a=data(m);e=a['E'];k=a['K'];q=a['Q']
k=k[k.t.between(1736,1858)&(k.hp==0)].copy();k['camp']=[site(x,y) if 'neutral' in n else '线' for x,y,n in zip(k.x,k.y,k.name)]
def score(t):
 r=e[e.t<=t].iloc[-1];return int(r.lane-7284),int(r.neutral-4791)
rows=[]
for _,g in k.groupby((k.camp!=k.camp.shift()).cumsum()):
 t=g.t.max()
 rows.append(dict(target=g.camp.iloc[0],first=g.t.min(),last=t,x=g.x.mean(),y=g.y.mean(),lane=score(t+.25)[0],neutral=score(t+.25)[1]))
pd.DataFrame(rows).to_csv(out/'mirror122_player.csv',index=False,encoding='utf-8-sig',float_format='%.2f')
print(pd.DataFrame(rows).round(1))
