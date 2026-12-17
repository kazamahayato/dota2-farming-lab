"""Make a standalone local VScript and verify it on replay observations, without installing."""
from verify import *
def bundle():
 text=''
 for key,file in [('micro_weights','weights'),('micro_gates','gates'),('micro_policy','policy'),('micro_controller','controller')]:
  src=(HERE/(file+'.lua')).read_text(encoding='utf-8-sig')
  for name in ['micro_weights','micro_gates','micro_policy']:
   src=src.replace('require("'+name+'")',name)
  text+='local '+key+'=(function()\n'+src+'\nend)()\n'
 text+='return micro_controller\n'
 return text
def check():
 code=bundle()
 lua=LuaRuntime(unpack_returned_tuples=True)
 lua.globals().package.loaded.micro_controller=lua.execute(code)
 log=pd.read_csv(HERE/'decisions.csv')
 n=total=0
 for split in ['test','external']:
  for r in [r for r in rows() if r['split']==split]:
   m=r['match']
   h,u,d=[pd.read_parquet(OUT/m/(k+'.parquet')) for k in ['H','U','samples']]
   h=h.set_index('f')
   for k,last in [(1,False),(1,True),(3,False)]:
    step=lua.execute((HERE/'mock.lua').read_text(encoding='utf-8-sig'))
    replay=d[d.kind==k].drop_duplicates('f').set_index('f')
    obs=h[['x','y','yaw']].join(replay[['damage','agi','age','bat','axe','fury','treads']],how='left').fillna(0)
    t={f:list(v) for f,*v in obs.itertuples(name=None)}
    actual=set()
    prev=-1
    def submit():
     id=step(k,prev in replay.index,last,prev,*t[prev],batch)
     if id:actual.add((prev,id))
    for f,*v in u[(u.kind==k)&u.f.between(17967,26999)&(u.hp>0)].sort_values(['f','id'])[['f','handle','id','x','y','hp','mx','armor','reach']].itertuples(index=False,name=None):
     if f!=prev:
      if prev!=-1:submit()
      prev=f;batch=lua.table()
     batch[len(batch)+1]=lua.table_from(v)
    if prev!=-1:submit()
    expected=log[(log.game==int(m))&(log.kind==k)&(log['mode']==('last' if last else 'farm'))]
    gold=set(zip(expected.f,expected.id))
    if gold!=actual: print(m,k,last,sorted(gold-actual),sorted(actual-gold))
    n+=len(gold&actual);total+=len(gold|actual)
 print('agreement',n,total)
 assert n==total==len(log)
 (HERE/'micro_controller.lua').write_text(code,encoding='ascii')
if __name__=='__main__':check()


