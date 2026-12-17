from long_ranges import *
def windows(m):
 a=data(m);ts=towers(a)
 if any(pd.isna(ts)):return []
 q=a['Q'];h=a['H'];i=a['I']
 if h.empty or q.empty:return []
 bf=i[(i.container=='H')&(i.slot<6)&(i['item']=='item_bfury')].t.min()
 valid=(q.t>max(ts))&(q.t>bf)&(q.t<1920)&(q['count']==9)&(np.interp(q.t,h.t,h.hp)>0)&(q.foe>=1500)&(q.y+.25385*(q.x+5805)>=3946)
 v=a['V'].t.values
 if len(v):valid&=np.searchsorted(v,q.t+1)==np.searchsorted(v,q.t-1)
 return [(round(g.t.min()+.5),int(g.t.max())) for _,g in q[valid].groupby((~valid).cumsum()[valid]) if g.t.max()-g.t.min()>30]
if __name__=='__main__':
 for path in sorted(cache.glob('*.lite')):
  m=path.stem
  if rank(m)=='传奇' and (w:=windows(m)): print(m,w)
