"""Export replay observations only, before or at 600s. Never feed later rewards into the start state."""
from restore import restore, CACHE, HERE
import pandas as pd, json, collections
dest=HERE/'starts_600'
dest.mkdir(exist_ok=True)
rows=[]
for f in sorted(CACHE.glob('*/orders_live.parquet')):
    m=int(f.parent.name)
    s=restore(m,600)
    h=s['hero']
    e=s['economy']
    orders=pd.read_parquet(f)
    upgrades=orders[(orders.t<=600)&(orders.order==11)]
    s['upgrade_orders']=upgrades[['t','ability_class']].to_dict('records')
    s['coordinates']='grid, world=(grid-128)*128 for tracked hero, courier and units'
    assert all(r['t']<=600 for r in [h,e,s['courier']]+s['inventory']+s['units']+s['upgrade_orders'])
    (dest/f'{m}.json').write_text(json.dumps(s,ensure_ascii=False,allow_nan=False,indent=1),encoding='utf8')
    kinds=collections.Counter(a['kind'] for a in s['units'])
    rows.append(dict(match=m,fold=int(orders.fold.iloc[0]),side=int(h['side']),level=int(h['level']),xp=int(h['xp']),hp=h['hp'],mana=h['mana'],wallet=e['wallet'],networth=e['nw'],world_x=round((h['x']-128)*128),world_y=round((h['y']-128)*128),lane=kinds['L']+kinds['S'],neutral=kinds['N'],upgrades=len(upgrades),main=' '.join(a['item'] for a in s['inventory'] if a['place']=='main'),courier=' '.join(a['item'] for a in s['inventory'] if a['place']=='courier')))
out=pd.DataFrame(rows)
assert len(out)==15
out.to_csv(dest/'index.csv',index=False,encoding='utf-8-sig')
print(out[['match','level','hp','wallet','networth','lane','neutral','upgrades']].to_string(index=False))
print(out[out.match==9143741984].to_string(index=False))
