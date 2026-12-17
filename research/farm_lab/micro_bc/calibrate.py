"""Fit debounce duration and score gate only on the validation matches."""
from train import *
def search(models,limits):
 val=load('val')
 cfg={}
 report=[]
 for kind,last in [(1,False),(1,True),(3,False)]:
  k=str(kind)
  d=val[(val.kind==kind)&(val.d<=320)].copy()
  for task in ('timing','lethal','rank'):
   d[task]=models[task+k].predict_proba(d[FEATURES])[:,1]
  d['score']=d.timing*(.8+.2*d['rank'])
  name='last1' if last else 'farm'+k
  actual=sum(len(a[(a.kind==kind)&((a.left==0) if last else True)]) for a in [pd.read_parquet(OUT/r['match']/'hits.parquet') for r in rows() if r['split']=='val'])
  if last:d=d[d.lethal>=limits['lethal'+k]]
  d=d.sort_values(['game','f','score','d','id'],ascending=[True,True,False,True,True])
  best=-1
  for gate in sorted(set([limits['timing'+k],.15,.2,.25,.3,.35,.4,.45,.50,.55,.60,.65])):
   sub=d[d.timing>=gate].drop_duplicates(['game','f'])
   signals=list(zip(sub.game,sub.f,sub.handle,sub.lead,sub.kill))
   for delay in range(6):
    n=tp=0;prev=lock=-100;game=None
    for m,f,h,lead,kill in signals:
     if game!=m:game=m;prev=lock=-100
     if f<lock:continue
     if prev+2<f or h!=target:start=f
     prev=f;target=h
     if f-start<delay:continue
     n+=1
     tp+=int(5<=lead<=10 and (not last or kill))
     lock=f+13
    score=2*tp/(actual+n)
    report.append([name,gate,delay,n,actual,tp,score])
    if score>best:
     cfg[name]=[gate,delay]
     best=score
  print(name,cfg[name],best)
 pd.DataFrame(report,columns='mode threshold delay orders actual matched f1'.split()).to_csv(HERE/'validation.csv',index=False)
 (HERE/'gates.lua').write_text('return {'+','.join('%s={%.17g,%d}'%(key,*v) for key,v in cfg.items())+'}',encoding='ascii')
if __name__=='__main__':search(*fit())

