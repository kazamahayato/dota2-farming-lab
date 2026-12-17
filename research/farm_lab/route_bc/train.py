from dataset import *
from model import Route,SCALES,objective,torch,F
from sklearn.model_selection import StratifiedGroupKFold
import time,sys,math
device='cuda' if torch.cuda.is_available() else 'cpu'
def player(r):
 m=r['match']
 path=ROOT/('local' if int(r['original']) else 'local/opp')/(m+'.json')
 if not path.exists():path=OUT/'extra'/(m+'.json')
 account=next(p.get('account_id') for p in json.loads(path.read_bytes())['players'] if p['hero_id']==1)
 return str(account) if account not in (None,0,4294967295) else 'masked'+m
def partition():
 src=rows()
 orig=[r for r in src if (ROOT/'local/opp'/(r['match']+'.state')).exists()]
 assert len(orig)==118
 groups=[player(r) for r in orig]
 label=[(int(r['slot'])//5)*2+int(r['rank']=='冠绝') for r in orig]
 part={}
 for j,(_,ind) in enumerate(StratifiedGroupKFold(7,shuffle=True,random_state=512).split(orig,label,groups)):
  for i in ind:part[orig[i]['match']]='test' if j==0 else 'val' if j==1 else 'train'
 for r in src:
  if r['match'] not in part:part[r['match']]='external' if player(r) not in groups else 'excluded'
 assert len(part)==len(src)
 return [(r,part[r['match']]) for r in src if part[r['match']]!='excluded']
def load(tag):
 seq=[];records=[]
 for row,subset in partition():
  if tag!=subset:continue
  with np.load(OUT/row['match']/'seq.npz') as z:
   valid=z['valid']
   info=dict(match=row['match'],rank=row['rank'],side=int(row['slot'])//5,split=tag,orders=int(z['orders']),n=int(valid.sum()))
   records.append(info)
   x=z['x'];names=z['names'].tolist()
   seq.append((x,np.flatnonzero(valid),*[z[k][valid] for k in ['y','res','act','zone']]))
 assert seq,tag
 arr=dict(x=np.stack([s[0] for s in seq]),gid=np.repeat(np.arange(len(seq)),[len(s[1]) for s in seq]))
 for j,k in enumerate(['idx','y','res','act','zone'],1):arr[k]=np.concatenate([s[j] for s in seq])
 return arr,records,names
def gpu(d,mu,sd):
 a={k:torch.as_tensor(v,device=device) for k,v in d.items()}
 a['x']=torch.as_tensor(np.clip((d['x']-mu)/sd,-5,5),device=device,dtype=torch.float32)
 a['y']=a['y']/torch.tensor(SCALES,device=device)[None,:,None]
 return a
def seq(d,ii):
 return d['x'][d['gid'][ii,None],d['idx'][ii,None]+torch.arange(60,device=device)]
@torch.no_grad()
def infer(net,d):
 net.eval()
 outs=[net(seq(d,i)) for i in torch.arange(len(d['idx']),device=device).split(384)]
 return [torch.cat(a) for a in zip(*outs)]
def fit(kind,epochs):
 torch.manual_seed(2026);np.random.seed(2026)
 torch.set_float32_matmul_precision('high')
 dt,rt,names=load('train');dv,rv,_=load('val')
 mu=dt['x'].mean((0,1));sd=dt['x'].std((0,1)).clip(.09)
 tr=gpu(dt,mu,sd);val=gpu(dv,mu,sd)
 arch=kind.split('_')[-1]
 net=Route(len(names),arch).to(device)
 # Apply the same random change of coordinate basis to all spatial vectors
 # in a sequence AND its labels. No changes to waves, team or map geometry.
 axes=[('x','y'),('aligned_x','aligned_y')]+[('dx'+str(j),'dy'+str(j)) for j in (1,3,7,15)]
 axes+=[(n,n[:-1]+'y') for n in names if n.endswith('x') and n not in ('x','aligned_x')]
 ij=torch.tensor([[names.index(x),names.index(y)] for x,y in axes],device=device)
 center=torch.tensor(mu,device=device);scale=torch.tensor(sd,device=device)
 def rotate(x,y):
  n=len(x);ang=torch.rand(n,device=device)*6.283185
  sn,cs=ang.sin(),ang.cos()
  rot=torch.stack([cs,sn,-sn,cs],1).view(n,2,2)
  a=(x*scale+center)[:,:,ij]
  x[:,:,ij]=(torch.bmm(a.reshape(n,-1,2),rot).view_as(a)-center[ij])/scale[ij]
  return x.clamp(-5,5),torch.bmm(y,rot)
 opt=torch.optim.AdamW(net.parameters(),weight_decay=.025)
 steps=math.ceil(len(tr['idx'])/384)
 sched=torch.optim.lr_scheduler.OneCycleLR(opt,max_lr=.00055 if arch=='transformer' else .0015,epochs=epochs,steps_per_epoch=steps,pct_start=.12)
 print(kind,'device',device,'train',len(rt),len(tr['idx']),'validation',len(rv),len(val['idx']),'weights',sum(p.numel() for p in net.parameters()),flush=True)
 log=[];best=float('inf');start=time.time()
 for ep in range(epochs):
  net.train();total=0
  for ii in torch.randperm(len(tr['idx']),device=device)[::2].split(192):
   opt.zero_grad(set_to_none=True)
   x,y=seq(tr,ii),tr['y'][ii]
   if kind.startswith('rot_'):x,y=rotate(x,y)
   with torch.autocast(device_type=device,dtype=torch.bfloat16,enabled=device=='cuda'):
    out=net(x)
   loss=objective(out,y,tr['res'][ii],tr['act'][ii])
   loss.backward()
   torch.nn.utils.clip_grad_norm_(net.parameters(),1.0)
   opt.step();sched.step()
   total+=loss.detach()
  c,p,pr,r,a=infer(net,val)
  err=torch.linalg.norm(c-val['y'],dim=2)
  score=float(err.mean()+.12*F.cross_entropy(r,val['res']))
  rec=dict(epoch=ep+1,loss=float(total/steps),score=score,val10=float(err[:,2].mean()*2000),val20=float(err[:,3].mean()*3100),resource=float((r.argmax(1)==val['res']).float().mean()),elapsed=round(time.time()-start,2))
  log.append(rec);print(ep+1,round(score,5),round(rec['val10']),round(rec['val20']),round(rec['resource'],3),rec['elapsed'],flush=True)
  if score<best:
   best=score
   torch.save(dict(kind=kind,weights=net.state_dict(),mu=torch.from_numpy(mu),sd=torch.from_numpy(sd),names=names,epoch=ep+1,train=[v['match'] for v in rt],val=[v['match'] for v in rv]),HERE/(kind+'.pt'))
  pd.DataFrame(log).to_csv(HERE/(kind+'_curve.csv'),index=False)
if __name__=='__main__':
 for key in sys.argv[1:] or ['transformer','gru','current']:fit(key,16)


