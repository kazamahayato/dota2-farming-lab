"""CPU inference for a prepared replay sample. Consume only observations up to the selected second."""
from pathlib import Path
import argparse,numpy as np,json
from model import Route,torch,SCALES,HORIZONS
here=Path(__file__).resolve().parent
class Policy:
 def __init__(self,kind='rot_current'):
  ck=torch.load(here/(kind+'.pt'),map_location='cpu',weights_only=True)
  self.names=ck['names'];self.mean=ck['mu'];self.std=ck['sd']
  self.model=Route(len(self.names),kind.split('_')[-1])
  self.model.load_state_dict(ck['weights']);self.model.eval()
 @torch.no_grad()
 def predict(self,history):
  x=torch.as_tensor(history,dtype=torch.float32)
  assert x.ndim==2 and x.shape[1]==len(self.names) and torch.isfinite(x).all()
  if self.model.kind=='current':x=x[-1:]
  else:assert len(x)==60
  pos=x[-1,6:8]*8000
  center,modes,logits,res,act=self.model(((x-self.mean)/self.std).clamp(-5,5).unsqueeze(0))
  xy=lambda v:(pos+v*torch.tensor(SCALES)[:,None]).round().int().tolist()
  return dict(horizons=HORIZONS,start=pos.round().int().tolist(),forecast=xy(center[0]),
   resources=dict(zip(['none','lane','neutral'],res.softmax(1)[0].tolist())),
   orders=dict(zip(['none','movement','lane','neutral','blink','stop','other'],act.softmax(1)[0].tolist())),
   hypotheses=[dict(weight=round(float(p),5),waypoints=xy(v)) for p,v in sorted(zip(logits.softmax(1)[0],modes[0]),key=lambda z:-z[0])])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('match');p.add_argument('time',type=int,choices=range(600,900),metavar='SECOND')
 p.add_argument('--model',default='rot_current');args=p.parse_args()
 policy=Policy(args.model)
 with np.load(here.parents[1]/'local'/'route_bc'/args.match/'seq.npz') as data:
  assert policy.names==data['names'].tolist()
  idx=args.time-600;past=data['x'][idx:idx+60]
  print(json.dumps(policy.predict(past),indent=2))

