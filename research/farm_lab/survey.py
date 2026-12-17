"""Review pilot inputs. The prefilter is descriptive, not a proof of isolation."""
import json, pathlib, datetime, csv
from collections import Counter
import pandas as pd
import numpy as np
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parent
def save(recs,name):
 pd.DataFrame(recs).to_csv(D/(name+'.csv'),encoding='utf-8-sig',index=False,float_format='%.4f')
def run():
 sec=pd.read_csv(ROOT/'pilot/rescan/seconds.csv.gz')
 check=[];inventory=[];windows=[];rules=[];pos=[]
 for k,v in sec.groupby('match'):
  r=v.iloc[0];game=json.load(open(ROOT/f'local/games/{k}.json','rb'))
  # Use the actual carry slot from earlier selection, not estimated role.
  pos.append((k,r.hero,r.group))
  keyinfo=next(i for i in cases if int(i['match'])==k);s=int(keyinfo['slot']);p=game['players'][s]
  st=p['stats'];base=dict(match=k,hero=r.hero,group=r.group,slot=s)
  paths=[f'local/games/{k}.raw',f'local/lanehp/{k}.npz',f'local/micro/{k}.gz',f'local/waves/{k}.txt',f'local/life/{k}.txt',f'local/transition/{k}.txt']
  g=pd.read_csv(ROOT/f'local/games/{k}.csv');g=g[g.slot==s]
  assert len(v[(v.t>=600)&(v.t<1200)])==600
  check.append(dict(**base,internal_hero=p['heroName'],start_utc=datetime.datetime.fromtimestamp(game['startDateTime'],datetime.timezone.utc).isoformat(),version=game['parserVersion'],missing='|'.join(h for h in paths if not (ROOT/h).is_file()),gold_rows=len(g),negative_without_death=((g.gold<0)&(g.reason!=1)).sum(),**{col:len(st.get(col) or []) for col in 'inventory itemPurchases itemGains levelTimes skillBuild cooldowns networthPerMinute'.split()},vitals=len((st.get('vitals') or {}).get('hp',[]))))
  for key in ['itemPurchases','inventory','itemGains','itemCastEvents','neutralTimeline']:
   for a in st.get(key) or []:
    t=a.get('t',a.get('time'))
    if t>1200:continue
    inventory.append(dict(**base,source=key,sec=t,item=a.get('itemName',a.get('item','')),slot_item=a.get('s'),cd_end=a.get('cdEnd'),charges=a.get('n'),enh=a.get('enh')))
  for width in [30,60,120]:
   for start in range(600,1201-width,width):
    u=v[(v.t>=start)&(v.t<start+width)]
    quiet=bool(u.alive.all() and not u.pvp.any())
    peer=u[['mate','foe']].min(axis=1)
    dist=peer.min()
    for radius in [12,16,20]:
     rules.append(dict(**base,width=width,radius=radius,start=start,quiet=quiet,screen=bool(quiet and dist>radius)))
    windows.append(dict(**base,start=start,end=start+width,width=width,quiet=int(quiet),min_ally=u.mate.min(),min_enemy=u.foe.min(),min_peer=dist,screen16=int(quiet and dist>16),x0=u.x.iloc[0],y0=u.y.iloc[0],x1=u.x.iloc[-1],y1=u.y.iloc[-1]))
 df=pd.DataFrame(check);inv=pd.DataFrame(inventory).sort_values(['match','sec']);w=pd.DataFrame(windows)
 assert len(df)==45 and not w.duplicated(['match','start','width']).any()
 summary=pd.DataFrame(rules).groupby(['width','radius']).agg(total=('match','size'),quiet=('quiet','sum'),candidate=('screen','sum')).reset_index()
 save(df,'coverage');save(inv,'item_timeline');save(w,'windows');save(w[w.screen16==1],'candidates');save(summary,'sensitivity')
 print(df[['inventory','itemPurchases','itemGains','levelTimes','skillBuild','cooldowns','networthPerMinute','vitals','gold_rows','negative_without_death']].agg(['min','max','sum']).T)
 print(df.version.value_counts());print(df.missing.value_counts());print(min(df.start_utc),max(df.start_utc));print(summary)
 print(w[w.screen16==1].groupby(['width','hero']).agg(n=('match','size'),games=('match','nunique')))
 print(df.groupby('hero').internal_hero.first())
 print(inv[(inv.match==9143741984)&inv.sec.between(550,725)&inv.item.isin(['item_recipe_bfury','item_bfury','item_broadsword'])].round(2).to_string(index=False))
 print('files',len(inv),len(w))
if __name__=='__main__':
 import sys
 sys.path.insert(0,str(ROOT))
 import os
 os.chdir(ROOT)
 from hp_data import games as cases
 run()
