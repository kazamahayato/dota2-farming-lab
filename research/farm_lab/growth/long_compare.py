from long_state import *
import blind_route as br
import math,re
cases=[('9147046504',1621),('9145888318',1681)]
def label(x,y):
 return site(x,y)
def process(m,start):
 a=data(m,True)
 q,h,k,e,b=[a[x].copy() for x in ['Q','H','K','E','B']]
 end=start+180
 q['d']=np.hypot(q.x.diff(),q.y.diff())
 q['move']='walk'
 for t in b.t[b.t.between(start-1,end+1)]:
  ix=q.loc[(q.t-t).abs()<.25,'d'].idxmax()
  if q.loc[ix,'d']>80:q.loc[ix,'move']='blink'
 q.loc[(q.d>1400)&(q.move=='walk'),'move']='other'
 q=q[q.t.between(start,end)].copy()
 assert q['count'].min()==9 and q.foe.min()>1500 and q.t.diff().max()<.3 and not a['V'].t.between(start,end).any()
 k=k[k.t.between(start,end)&k.inf.isin(['idota_unknown','iitem_bfury'])].copy()
 k['camp']=[label(x,y) if 'neutral' in name else ('中' if abs(x-y)<2400 else '上') for x,y,name in zip(k.x,k.y,k.name)]
 k.loc[(k.camp=='?')&k.name.str.contains('dark_troll')&(k.x<-5000),'camp']='B'
 k['visit']=((k.t.diff()>4)|(k.camp!=k.camp.shift())).cumsum()
 v=[]
 direct=k[k.inf=='idota_unknown']
 swing=[]
 for at in h.t[h.t.between(start,end) & (h.last_attack.diff()>0)]:
  j=direct.iloc[(direct.t-at).abs().argmin()]
  if abs(j.t-at)<=.34 and 'neutral' in j['name']:swing.append(j.t)
 h=h[h.last_attack.diff()>0]
 for z,g in k.groupby('visit'):
  lo=g.t.min();hi=g.t.max()
  s=h[h.t.between(lo-.08,hi+.30)]
  c_neutral=g.camp.iloc[0] not in ['上','中']
  v.append(dict(match=m,rank=rank(m),start=lo,end=hi,at=lo-start,site=g.camp.iloc[0],x=g.x.iloc[0],y=g.y.iloc[0],attacks=sum(lo<=x<=hi for x in swing) if c_neutral else len(s),kills=(g.hp==0).sum(),sec=hi-lo))
 v=pd.DataFrame(v)
 v['gap']=v.start-v.end.shift()
 v['jump']=[sum((b.t>l)&(b.t<=r)) for l,r in zip(v.end.shift(fill_value=start),v.start)]
 v['walk']=[q.loc[(q.t>l)&(q.t<=r)&(q.move=='walk'),'d'].sum() for l,r in zip(v.end.shift(fill_value=start),v.start)]
 for key in ['match','rank']:q[key]=v[key].iloc[0]
 q['at']=q.t-start
 rows=[]
 for j in [0,1,2,3]:
  l=start+60*j if j<3 else start
  r=l+60 if j<3 else end
  s=q[q.t.between(l,r,inclusive='left')]
  inc=e[e.t<=r].iloc[-1]-e[e.t<=l].iloc[-1]
  f=v[v.start.between(l,r,inclusive='left')]
  n=f[~f.site.isin(['上','中'])]
  rows.append(dict(match=m,rank=rank(m),minute=j+1 if j<3 else 'all',lane=inc.lane,wild=inc.neutral,total=inc.lane+inc.neutral,lh=inc.lh,walk=s[s.move=='walk'].d.sum(),blink=s[s.move=='blink'].d.sum(),jumps=sum(s.move=='blink'),other=sum(s.move=='other'),foe=s.foe.min(),ally_s=sum(s.ally<1500)/len(s)*(r-l),home=((s.y+.25385*(s.x+5805))>=3946).mean(),direct_hits=len(k[k.t.between(l,r,inclusive='left')&(k.inf=='idota_unknown')&k.name.str.contains('neutral')]),attacks=sum(l<=x<r for x in swing),route=''.join(f.site)))
 return q,v,pd.DataFrame(rows)
def replay(m,start,v):
 src=cache/(m+'.fulldata')
 times=[start]+[float(x)+.25 for x in v.end if x<start+179]
 a=br.plan(m,src,times,True)
 a['actual']=[next(iter(v[v.start>t].site),'') for t in a.t]
 a['route']=[''.join('上' if k=='L' else site(int(x)*100+50,int(y)*100+50) for k,x,y in re.findall('([NL])(-?[0-9]+)_(-?[0-9]+)',path)) for path in a.path]
 a['rank']=rank(m)
 return a
if __name__=='__main__':
 br.lua=br.lua.replace('1200-t','3000-t')
 groups=[[],[],[],[],[]]
 for m,t in cases:
  q,v,r=process(m,t)
  print(r.round(1).to_string(index=False))
  for g,df in zip(groups,[q,v,r,resources(m,[t,t+60,t+120]),replay(m,t,v)]):g.append(df)
 for name,g in zip(['track','visits','results','stock','ai'],groups):
  pd.concat(g).to_csv(out/('long_'+name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.4f')


