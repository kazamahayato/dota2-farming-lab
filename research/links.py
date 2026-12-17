import numpy as np,pandas as pd,json
from pathlib import Path
P=Path("pilot"); O=P/'links';O.mkdir(exist_ok=True)
groups=['职业','冠绝','超凡','万古','传奇']
m=pd.read_csv(P/'matches.csv')
f=pd.read_csv(P/'farm.csv').query('target==1').merge(m[['match','hero','group']],on='match')
assert (f.gold>0).all()
d=f.groupby(['match','t'],as_index=False,sort=True).agg(x=('x','first'),y=('y','first'),slot=('slot','first'),hero=('hero','first'),group=('group','first'),gold=('gold','sum'),items=('gold','size'),kind=('source',lambda s:int(s.min()) if s.min()==s.max() else 0))
assert f.groupby(['match','t'])[['x','y']].nunique().max().max()==1
d['Xnorm']=np.where(d.slot<5,d.x,256-d.x);d['Ynorm']=np.where(d.slot<5,d.y,256-d.y)
def save(a,n):a.to_csv(O/(n+'.csv'),index=False,float_format='%.5f',encoding='utf-8-sig')
save(d,'nodes')
links=[];stats=[];games=[]
for r in m.itertuples():
 q=d[d.match==r.match].copy().reset_index(drop=True)
 duration=json.load(open(f'local/games/{r.match}.json','rb'))['durationSeconds']
 games.append([r.hero,r.group,r.match,duration,json.loads(q[['t','Xnorm','Ynorm','kind','gold','items']].to_json(orient='values'))])
 a=q[['match','hero','group']].copy()
 for c in ['t','Xnorm','Ynorm','kind','gold']:
  a[c+'0']=q[c].shift()
  a[c+'1']=q[c]
 a['dt']=q.t.diff();dx=q.Xnorm.diff();dy=q.Ynorm.diff();a['length']=np.hypot(dx,dy)
 ang=np.arctan2(dy,dx);a['turn']=np.degrees(np.arccos(np.cos(ang.diff()))).where((a.length>0)&(a.length.shift()>0))
 a=a.iloc[1:].copy();links.append(a)
 for name,start,end in [('full',0,duration),('10-20',600,1200)]:
  assert end<=duration
  b=a[(a.t0>=start)&(a.t1<end)&a.length.notna()].copy()
  b.loc[b.index[:1],'turn']=np.nan
  t=b.dt;l=b.length;mins=(end-start)/60
  stats.append(dict(period=name,hero=r.hero,group=r.group,match=r.match,lines=len(b),nodes_pm=q.t.between(start,end,inclusive='left').sum()/mins,gpm=q.loc[(q.t>=start)&(q.t<end),'gold'].sum()/mins,dt50=t.median(),dt90=t.quantile(.9),len50=l.median(),len90=l.quantile(.9),same_pct=100*(l==0).mean(),cells_pm=l.sum()/mins,turn50=b.turn.median(),turn_n=b.turn.count(),switch_pct=100*(b.kind0!=b.kind1).mean(),**{lab:t[mask].median() for lab,mask in [('same',l==0),('short',(l>0)&(l<=8)),('middle',(l>8)&(l<=24)),('long',l>24)]}))
a=pd.concat(links);s=pd.DataFrame(stats)
save(a,'edges');save(s,'games')
summary=s.groupby(['period','group'],sort=False).median(numeric_only=True).drop(columns='match').reset_index()
save(summary,'summary')
print(len(d),len(a),a.length.count(),d.kind.value_counts().to_dict())
print(summary.drop(columns=['lines','turn_n','switch_pct']).round(1).to_string(index=False))
(O/'data.json').write_text(json.dumps(games,ensure_ascii=False,separators=(',',':')),encoding='utf8')
