"""Replay observations through actual Lua policy. No feedback into game state."""
from train import *
import sys
sys.path.insert(0,str(BASE/'farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
def runtime():
 lua=LuaRuntime(unpack_returned_tuples=True)
 lua.globals().package.loaded.micro_weights=lua.execute((HERE/'weights.lua').read_text('ascii'))
 lua.globals().package.loaded.micro_gates=lua.execute((HERE/"gates.lua").read_text("ascii"))
 p=lua.execute((HERE/'policy.lua').read_text('utf-8-sig'))
 lua.globals().P=p
 assert list(p.features.values())==FEATURES
 return lua,p
def replay():
 lua,p=runtime()
 # Regression check the exact same observations against Python and Lua.
 metrics=json.loads((HERE/'metrics.json').read_text())
 models,limits=fit()
 for key,x in limits.items():assert abs(metrics['thresholds'][key]-x)<1e-10
 scores=0
 for split in ['test','external']:
  z=load(split)
  for k,model in models.items():
   d=z[z.kind==int(k[-1])].sample(300,random_state=21)
   a=model.predict_proba(d[FEATURES])[:,1]
   b=[p.score(k,lua.table_from(row)) for row in d[FEATURES].values]
   assert np.max(np.abs(a-b))<1e-10
   scores+=len(a)
 print('parity',scores,flush=True)
 step=lua.eval('''function(s,t,k,b,last)
 local act,c=P.step(s,t,k,b,last)
 if act=="attack" then return c.id,c.lethal,c.timing,c.finish end
 end''')
 events=[];calls=[];total={}
 for r in rows():
  if r['split'] not in ['test','external']:continue
  m=r['match']
  d=pd.read_parquet(OUT/m/'samples.parquet')
  a=pd.read_parquet(OUT/m/'hits.parquet')
  for kind in (1,3):
   hits=a[a.kind==kind].copy()
   hits['game']=m
   events.append(hits)
   s=lua.table();only=lua.table()
   prev=-100
   groups=d[d.kind==kind].sort_values(['f','id'])
   for row in groups[['f','id','handle','x','y','hx','hy']+FEATURES].itertuples(index=False,name=None):
    f=row[0]
    if f!=prev:
     if prev>=0:flush()
     prev=f;batch=lua.table();meta={}
     def flush():
      for name,state,strict in [('farm',s,False),('last',only,True)]:
       if kind==3 and strict:continue
       ret=step(state,prev/30,kind,batch,strict)
       if ret:
        id,finish,t,pred=ret
        z=meta[id]
        calls.append([m,kind,name,prev,prev/30,id,*z[2:7],z[7],z[8],finish,t,pred])
    id=row[1];meta[id]=row
    batch[len(batch)+1]=lua.table(id=id,x=lua.table_from(row[7:]))
   if prev>=0:flush()
 print('calls',len(calls),flush=True)
 d=pd.DataFrame(calls,columns='game kind mode f time id handle x y hx hy distance hp lethal timing finish'.split())
 h=pd.concat(events,ignore_index=True)
 summary={'parity':scores}
 for mode,k in [('farm',1),('farm',3),('last',1)]:
  actual=h[(h.kind==k)&((h.left==0) if mode=='last' else True)]
  orders=d[(d.kind==k)&(d['mode']==mode)]
  seen=set();result={}
  counts={}
  for m,g in orders.groupby('game'):
   b=actual[actual.game==m]
   for row in g.itertuples():

    offset=b.impact.values-row.f
    same=b.handle.values==row.handle
    match=np.flatnonzero((offset>=5)&(offset<=10)&same)
    if len(match):
     idx=b.index[match[0]]
     assert idx not in seen
     seen.add(idx)
     reason='matched'
     d.loc[row.Index,'actual_kill']=int(h.left[idx]==0)
    elif ((offset>=5)&(offset<=10)).any():reason='other_target'
    elif ((offset>=11)&(offset<=17)&same).any():reason='earlier'
    elif ((offset>=0)&(offset<=4)&same).any():reason='later'
    else:reason='no_nearby_match'
    d.loc[row.Index,'alignment']=reason
    counts[reason]=counts.get(reason,0)+1
  result.update(actual=len(actual),orders=len(orders),matched=len(seen),precision=len(seen)/len(orders),recall=len(seen)/len(actual),alignment=counts)
  result['actual_lethal']=int((actual.left==0).sum())
  result['matched_lethal']=int((h.loc[list(seen),'left']==0).sum())
  summary[mode+str(k)]=result
 print(summary)
 d.to_csv(HERE/'decisions.csv',index=False,float_format='%.5f')
 (HERE/'rollout.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':replay()


