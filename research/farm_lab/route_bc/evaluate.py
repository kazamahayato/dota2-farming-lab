"""Lock weights on validation, compare predictions on disjoint replay IDs."""
from train import *
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
def restore(name):
 ck=torch.load(HERE/(name+'.pt'),map_location='cpu',weights_only=True)
 model=Route(len(ck['names']),name.split('_')[-1]);model.load_state_dict(ck['weights'])
 return model.to(device).eval(),ck
def evaluate():
 torch.set_float32_matmul_precision('highest')
 methods=['transformer','gru','current','rot_transformer','rot_gru','rot_current']
 scores={k:pd.read_csv(HERE/(k+'_curve.csv')).score.min() for k in methods}
 best=min(scores,key=scores.get)
 print('locked',best,scores)
 (HERE/'chosen.txt').write_text(best)
 dt,rt,names=load('train');dv,rv,_=load('val')
 def features(d):return d['x'][d['gid'],d['idx']+59]
 def axis(d,n):return features(d)[:,names.index(n)]
 def velocity(d):return features(d)[:,[names.index('dx1'),names.index('dy1')]]*350
 def scale(q):
  err=[np.linalg.norm(q['y']-velocity(q)[:,None]*c,axis=2).mean(0) for c in np.arange(0,5.01,.1)]
  return np.argmin(err,0)/10
 damp=scale(dv);print('extrapolate seconds',damp)
 lr=make_pipeline(StandardScaler(),LogisticRegression(max_iter=500)).fit(features(dt),dt['res'])
 parts=[];details=[];meta=rt+rv
 for tag in ['test','external']:
  d,rec,n=load(tag);assert n==names
  meta+=rec
  y=d['y'];grp=np.array([r['match'] for r in rec])[d['gid']]
  side=np.array([r['side'] for r in rec])[d['gid']]
  quiet=(axis(d,'lane3')==0)&(axis(d,'neutral3')==0)&(axis(d,'last_2')==0)&(axis(d,'last_3')==0)
  move=np.linalg.norm(y[:,2],axis=1)>1400
  turn=(velocity(d)*y[:,2]).sum(1)<0
  retreat=turn&move&(np.linalg.norm(velocity(d),axis=1)>160)
  fields=dict(match=grp,t=d['idx']+600,split=tag,side=side,zone=d['zone'],quiet=quiet,travel=move,reverse=retreat,res=d['res'],act=d['act'])
  fields['x']=axis(d,'x')*8000;fields['y']=axis(d,'y')*8000
  for j,h in enumerate(HZ):fields[f'true_x{h}']=fields['x']+y[:,j,0];fields[f'true_y{h}']=fields['y']+y[:,j,1]
  def save_result(label,est,re=None,ac=None):
   e=np.linalg.norm(y-est,axis=2)
   for j,h in enumerate(HZ):fields[f'{label}_{h}']=e[:,j]
   if re is not None:fields[label+'_res']=re
   if ac is not None:fields[label+'_act']=ac
  save_result('stationary',np.zeros_like(y),np.full(len(y),np.bincount(dt['res']).argmax()),np.full(len(y),np.bincount(dt['act']).argmax()))
  save_result('inertia',velocity(d)[:,None]*damp[None,:,None],lr.predict(features(d)))
  for method in methods:
   model,ck=restore(method)
   assert ck['train']==[r['match'] for r in rt] and ck['val']==[r['match'] for r in rv] and ck['names']==names
   c,p,pr,r,a=infer(model,gpu(d,ck['mu'].numpy(),ck['sd'].numpy()))
   c=c.cpu().numpy()*np.array(SCALES)[None,:,None]
   save_result(method,c,r.argmax(1).cpu().numpy(),a.argmax(1).cpu().numpy())
   if method==best:
    probs=pr.softmax(1).cpu().numpy()
    modes=p.cpu().numpy()*np.array(SCALES)[None,None,:,None]
    for j,h in enumerate(HZ):
     fields[f'pred_x{h}']=fields['x']+c[:,j,0];fields[f'pred_y{h}']=fields['y']+c[:,j,1]
    for j in range(3):fields['p'+str(j)]=r.softmax(1)[:,j].cpu().numpy()
    save_result('mode1',modes[np.arange(len(y)),probs.argmax(1)])
    k=np.linalg.norm(modes-y[:,None],axis=-1).mean(2).argmin(1)
    save_result('oracle5',modes[np.arange(len(y)),k])
    fields['pred_move10']=np.linalg.norm(c[:,2],axis=1)
    fields['heading10']=(c[:,2]*y[:,2]).sum(1)>0
  details.append(pd.DataFrame(fields))
 meta=pd.DataFrame(meta);assert meta.match.is_unique
 meta.to_csv(HERE/'splits.csv',index=False,encoding='utf-8-sig')
 allrows=pd.concat(details,ignore_index=True)
 allrows.to_parquet(HERE/'heldout.parquet',index=False)
 for key,x in [('both',allrows),('test',details[0]),('external',details[1]),('quiet',allrows[allrows.quiet]),('travel',allrows[allrows.travel]),('reverse',allrows[allrows.reverse]),('safe',allrows[allrows.zone==0]),('off',allrows[allrows.zone==2]),('radiant',allrows[allrows.side==0]),('dire',allrows[allrows.side==1])]:
  for model in ['stationary','inertia']+methods+['mode1','oracle5']:
   r=dict(subset=key,model=model,games=x.match.nunique(),n=len(x))
   for hz in HZ:
    err=x[f'{model}_{hz}']
    r['mean'+str(hz)]=err.mean();r['median'+str(hz)]=err.median()
    r['within'+str(hz)]=(err<=800).mean()
   for ycol in ['res','act']:
    nm=model+'_'+ycol
    if nm in x:
     r[ycol+'_accuracy']=(x[nm]==x[ycol]).mean()
     r[ycol+'_balanced']=balanced_accuracy_score(x[ycol],x[nm])
   parts.append(r)
 summary=pd.DataFrame(parts);summary.to_csv(HERE/'metrics.csv',index=False,float_format='%.6f')
 print(meta.groupby('split').agg(games=('match','size'),orders=('orders','sum'),n=('n','sum')))
 print(summary[(summary.subset=='both')|(summary.model==best)][['subset','model','games','n','mean2','mean5','mean10','mean20','within10','res_accuracy','res_balanced','act_accuracy']].round(3).to_string(index=False))
 # Clustered bootstrap, units are matches.
 dr=[]
 for group,x in [('both',allrows),('external',details[1]),('off',allrows[allrows.zone==2]),('quiet',allrows[allrows.quiet])]:
  for base in ['stationary','inertia','current','rot_current','rot_transformer','transformer']:
   for label in ['2','5','10','20','res']:
    if label=='res':delta=(x[best+'_res']==x.res).astype(float)-(x[base+'_res']==x.res).astype(float)
    else:delta=x[best+'_'+label]-x[base+'_'+label]
    arr=delta.groupby(x.match).agg(['sum','size']).to_numpy()
    samples=np.random.default_rng(102).choice(arr,(3000,len(arr)),axis=0).sum(1)
    lo,hi=np.quantile(samples[:,0]/samples[:,1],[.025,.975])
    dr.append(dict(group=group,ref=base,metric=label,mean=delta.mean(),low=lo,high=hi))
 pd.DataFrame(dr).to_csv(HERE/'intervals.csv',index=False,float_format='%.5f')
 print('turns',allrows[allrows.reverse].heading10.mean(),'travel',allrows[allrows.travel].heading10.mean())
 print(pd.crosstab(allrows.res,allrows[best+'_res']))
if __name__=='__main__':evaluate()

