"""Shared sequence policy. No rank, player identity, match ID, or future state is a feature."""
import math,torch
from torch import nn
import torch.nn.functional as F
HORIZONS=[2,5,10,20]
SCALES=[550.,1150.,2000.,3100.]
MODES=5
class Route(nn.Module):
 def __init__(self,d,kind='transformer'):
  super().__init__()
  self.kind=kind
  self.trunk=nn.Sequential(nn.Linear(d,128),nn.LayerNorm(128),nn.GELU())
  if kind=='transformer':
   self.pos=nn.Parameter(torch.randn(1,60,128)*.04)
   self.encoder=nn.TransformerEncoder(nn.TransformerEncoderLayer(128,4,640,.13,activation='gelu',batch_first=True,norm_first=True),4,enable_nested_tensor=False)
  elif kind=='gru':self.encoder=nn.GRU(128,128,2,batch_first=True,dropout=.15)
  self.output=nn.Sequential(nn.LayerNorm(256),nn.Linear(256,256),nn.GELU(),nn.Dropout(.12),nn.Linear(256,8+MODES*9+3+7))
 def forward(self,x):
  h=self.trunk(x)
  # Encoder sees only [q-59,q]. Last position is the sole query.
  if self.kind=='transformer':v=self.encoder(h+self.pos)[:,-1]
  elif self.kind=='gru':v=self.encoder(h)[0][:,-1]
  else:v=h[:,-1]
  z=self.output(torch.cat((v,h[:,-1]),1)).float()
  c,p,pr,r,a=z.split((8,MODES*8,MODES,3,7),1)
  return c.view(-1,4,2),p.view(-1,MODES,4,2),pr,r,a
def objective(out,y,res,act):
 c,p,pr,r,a=out
 dist=lambda z:torch.sqrt(.0025+z.square().sum(-1))
 cost=dist(p-y[:,None]).mean(-1)
 win=cost.detach().argmin(1)
 # Auxiliary heads never supply the trajectory input.
 return dist(c-y).mean()+.55*cost.min(1).values.mean()+.10*F.cross_entropy(pr,win)+.21*F.cross_entropy(r,res)+.09*F.cross_entropy(a,act)

