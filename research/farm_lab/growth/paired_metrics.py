from paired_plan import *
from blind_route import site
import math
tables={name:[] for name in ['camps','blinks','windows','points']}
for m,r,t,times in cases:
 data=read(m)
 h,k,q,e,b=[data[z].copy() for z in ['H','K','Q','E','B']]
 q['dx']=q.x.diff();q['dy']=q.y.diff();q['ds']=np.hypot(q.dx,q.dy)
 q['cast']=False
 for bt in b.t[b.t.between(t-1,t+29)]:
  ix=q.loc[(q.t-bt).abs()<.22,'ds'].idxmax()
  assert q.loc[ix,'ds']>300
  q.loc[ix,'cast']=True
  pt=q.loc[ix]
  tables['blinks'].append(dict(rank=r,match=m,t=bt,from_x=pt.x-pt.dx,from_y=pt.y-pt.dy,to_x=pt.x,to_y=pt.y,distance=pt.ds))
 k=k[k.t.between(t-.01,t+28)].copy()
 k['site']=[site(x,y) for x,y in zip(k.x,k.y)]
 assert list(k.site.unique())==list('HIFE')
 def motion(a,z):
  seg=q[(q.t>a)&(q.t<=z)]
  return dict(walk=seg[~seg.cast].ds.sum(),jumps=seg.cast.sum(),blink=seg[seg.cast].ds.sum(),total=seg.ds.sum(),foe=seg.foe.min(),ally=seg.ally.min())
 prev=t
 for c,g in k.groupby('site',sort=False):
  start,end=g.t.min(),g.t.max()
  main=g[g.inf=='idota_unknown']
  swings=h[(h.last_attack.diff()>0)&h.t.between(start-.08,end+.3)]
  assert abs(start-main.t.min())<.12
  row=dict(rank=r,match=m,camp=c,start=start,end=end,clear=end-start,transfer=start-prev,attacks=len(swings),direct=len(main),splash=len(g)-len(main),kills=(g.hp==0).sum(),cleave_kills=((g.hp==0)&(g.inf=='iitem_bfury')).sum(),attack_walk=motion(start,end)['walk'],**motion(prev,end))
  tables['camps'].append(row)
  prev=end
 for label,a,z in [('4camps',t,prev),('matched',k[k.site=='H'].t.max(),k[k.site=='F'].t.max()),('28s',t,t+28)]:
  g=q[q.t.between(a,z)]
  assert g['count'].min()==9 and g.t.diff().max()<.21 and (g.y+.25385*(g.x+5805)>=3946).all()
  assert not data['V'].t.between(a-2,z+2).any()
  money=e[e.t<=z+.12].iloc[-1]-e[e.t<=a+(.12 if label=='matched' else 0)].iloc[-1]
  tables['windows'].append(dict(rank=r,match=m,scope=label,seconds=z-a,lane=money.lane,neutral=money.neutral,**motion(a,z)))
 tables['points']+=q[q.t.between(t,t+28)].assign(rank=r,match=m).to_dict('records')
for name,rows in tables.items():
 df=pd.DataFrame(rows)
 df.to_csv(out/('paired_'+name+'.csv'),index=False,float_format='%.4f',encoding='utf-8-sig')
 if name!='points':print(df.drop(columns=['match']).round(2).to_string(index=False))
