"""Read the last known state at an arbitrary horn-relative game second, without future joins."""
from storage import *
def restore(m,q):
 if not 1<=q<=1350:raise ValueError('time outside cached range')
 def known(table):return table[table.t<=q].sort_values('tick')
 def last(k):
  df=known(read(m,k))
  if df.empty:return None
  row=df.iloc[-1].to_dict()
  row['age_s']=round(q-row['t'],4)
  return row
 u=known(read(m,'U')).drop_duplicates('handle',keep='last')
 p=pd.read_parquet(CACHE/str(m)/'P.parquet',filters=[('t','<=',q)])
 p=p.drop_duplicates('handle',keep='last')
 dead=known(read(m,'D')).handle
 p=p[(p.life==0)&(p.hp>0)&~p.handle.isin(dead)]
 p=p.merge(u[['handle','kind','name','team','range','dmg_min','dmg_max','base_ms','gold_min','gold_max']],on='handle')
 i=known(read(m,'I')).drop_duplicates(['container','slot'],keep='last')
 i=i[i.handle>0].copy()
 i['place']=np.select([i.container=='C',i.slot<6,i.slot<9,i.slot<15],['courier','main','backpack','stash'],'special')
 economy=last('E');economy['wallet']=economy['reliable']+economy['unreliable']
 g=game(m)
 # Static tower list covers dormant towers not yet present in entity change stream.
 removed={x['building'] for x in g['buildingKills'] if x['time']<=q}
 tower=[x for x in g['towers'] if 'npc_'+x['name'] not in removed]
 return dict(match=m,q=q,hero=last('H'),economy=economy,courier=last('C'),inventory=i.to_dict('records'),units=p.to_dict('records'),tower_sites=tower)
if __name__=='__main__':
 for m,q in [(9143741984,610.23),(9143742535,611.07)]:
  o=restore(m,q)
  print(m,q,'wallet',o['economy']['wallet'],'nw',o['economy']['nw'],collections.Counter(a['kind'] for a in o['units']),len(o['tower_sites']))
  assert max(x['t'] for x in o['units']+o['inventory']+[o['hero'],o['economy'],o['courier']])<=q
  (HERE/f'state_{m}.json').write_text(json.dumps(o,ensure_ascii=False,indent=1,allow_nan=False),encoding='utf8')
 # Check the distinction between stash, courier, main and combined product.
 for q,place in [(554.3,'stash'),(560,'courier'),(588,'main')]:
  o=restore(9143741984,q)
  assert any(i['handle']==3524181 and i['place']==place for i in o['inventory'])
 assert any(i['item']=='item_bfury' and i['place']=='main' for i in restore(9143741984,720)['inventory'])
 print('item checks passed')
