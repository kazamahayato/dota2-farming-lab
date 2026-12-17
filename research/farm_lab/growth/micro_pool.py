from pathlib import Path
import pandas as pd,numpy as np
b=Path(__file__).resolve().parent
root=b.parents[1]/'local'
o=b/'oracle'
def metrics(g):
 a=g[g.kind=='idota_unknown'].sort_values('t')
 c=g[g.kind=='iitem_bfury']
 if len(a)<2 or a.t.diff().min()<.35:return {}
 times=a.t.to_numpy()
 if len(c) and np.abs(c.t.to_numpy()[:,None]-times).min(axis=1).max()>.08:return {}
 d=np.diff(times)
 count=np.array([sum(abs(c.t-t)<.08) for t in times])
 return dict(sec=times[-1]-times[0],sw=len(a),first=a.unit.iloc[0],coverage=count.mean(),initial=count[0],cleaves=len(c),interval=d.mean(),pace=np.median(d),maxgap=d.max(),idle=np.maximum(0,d-np.median(d)-.06).sum(),lastgap=d[-1],hits=','.join(a.unit),gaps=','.join(str(round(x,2)) for x in d),splash=','.join(map(str,count)),extra=len(g)-len(a)-len(c),firstt=times[0])
if __name__=='__main__':
 exec((b/'batch_eval.py').read_text(encoding='utf-8-sig').split('records=[]')[0])
 rows=[]
 for p in (root/'benchSwing').glob('*.txt'):
  mid=int(p.stem)
  lines=p.read_text().splitlines()
  d=pd.DataFrame([r.split()[1:] for r in lines if r.startswith('W ')],columns='t owner birth x y kill died gold species'.split())
  for key in d.columns[:-1]:d[key]=d[key].astype(float)
  d['end']=np.where(d.t>0,d.t,np.where(d.kill>0,d.kill,np.where(d.died>0,d.died,1205)))
  h=pd.DataFrame([r.split()[1:] for r in lines if r.startswith('K ')],columns='t unit x y dmg hp kind tp ench'.split())
  h.t=h.t.astype(float)
  bags=[r.split() for r in (root/'benchItems'/p.name).read_text().splitlines() if r.startswith('H ')]
  at=np.array([float(l[1]) for l in bags])
  e=np.array([r.split()[1:] for r in (root/'bench20'/p.name).read_text().splitlines() if r.startswith('H ')],float)
  for (x,y),c in d.groupby(['x','y']):
   if not (c.owner==slots[mid]).any():continue
   c=c.copy()
   parents=c[c.species=='mud_golem']
   for j,r in c[c.species=='mud_golem_split'].iterrows():
    ds=(parents.end-r.birth).abs()
    if len(ds) and ds.min()<.6:c.loc[j,'birth']=parents.loc[ds.idxmin(),'birth']
   for birth,k in c.groupby(c.birth.round()):
    if not (k.owner==slots[mid]).all() or k.t.min()<600 or k.t.max()>1200 or len(k)<2:continue
    if ((c.birth.round()!=birth)&(c.birth<k.t.max())&(c.end>k.birth.min())).any():continue
    z=events[(events.match==mid)&~events.lane&events.post&(events.t<=k.t.min()+.01)&(events.end>=k.t.max()-.01)&(events.n==len(k))]
    if len(z)!=1:continue
    z=z.iloc[0]
    v=h[(h.t>=z.t-.01)&(h.t<=z.end+.01)]
    if set(v.unit)!=set(k.species):continue
    a=metrics(v)
    if not a or v.t.max()-z.end<-.1:continue
    env=e[(e[:,0]>=z.t-.2)&(e[:,0]<=z.end+.1)]
    if not len(env) or env[:,2].min()<1500 or env[:,3].min()<1100:continue
    bag=bags[np.argmin(abs(at-z.t))]
    items=','.join(w[5:] for w in bag[3:])
    if 'bfury' not in items or 'power_treads' not in items:continue
    rows.append(dict(match=mid,t=z.t,x=z.x,y=z.y,level=int(bag[2]),items=items,ench=v.ench.iloc[0],combo=','.join(sorted(k.species)),**a))
 df=pd.DataFrame(rows);df.to_csv(o/'micro_pool.csv',index=False)
 print(len(df),df.match.nunique(),df.combo.value_counts())
