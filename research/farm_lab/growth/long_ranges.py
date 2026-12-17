from long_data import *
def rank(m):
 f=cache/'extra'/(m+'.json')
 if not f.exists():return d.loc[d.match==int(m),'rank'].iloc[0]
 return {5:'传奇',8:'冠绝'}[next(x['rank_tier'] for x in json.loads(f.read_bytes())['players'] if x['hero_id']==1)//10]
def segments(m):
 a=data(m)
 ts=towers(a)
 if any(pd.isna(ts)):return
 q=a['Q'];h=a['H'];i=a['I']
 if h.empty or q.empty:return
 bf=i[(i.container=='H')&(i.slot<6)&(i['item']=='item_bfury')].t.min()
 valid=(q.t>max(ts))&(q.t>bf)&(q.t<1920)&(q['count']==9)&(np.interp(q.t,h.t,h.hp)>0)&(q.foe>=1500)
 v=a['V'].t.values
 if len(v):valid&=np.searchsorted(v,q.t+1)==np.searchsorted(v,q.t-1)
 for _,g in q[valid].groupby((~valid).cumsum()[valid]):
  l,r=g.t.min(),g.t.max()
  if r-l<180:continue
  half=(g.y+.25385*(g.x+5805)>=3946)
  print(m,rank(m),round(max(ts)),round(l,1),round(r,1),int(r-l),'ally',round((g.ally<1500).sum()/15),'home%',round(half.mean()*100),'lvl',int(h[h.t<l].iloc[-1].level))
if __name__=='__main__':
 for path in sorted(cache.glob('*.lite')):segments(path.stem)

