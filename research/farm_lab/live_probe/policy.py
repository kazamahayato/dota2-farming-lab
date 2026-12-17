"""Small non-parametric movement policy with one vote per independent match."""
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def features(x,y,hp,mana):
    return np.stack(np.broadcast_arrays(np.asarray(x)/512,np.asarray(y)/512,np.asarray(hp)/400,np.asarray(mana)/250),axis=-1)
class Policy:
    def __init__(self):
        with np.load(HERE/'opening.npz') as data:
            self.states=data['states'];self.actions=data['actions'];self.games=data['games']
    def predict(self,x,y,hp,mana):
        state=features(x,y,hp,mana)
        d=np.linalg.norm(self.states-state,axis=1)
        ids=[]
        for i in np.argsort(d):
            if d[i]>3:break
            if any(self.games[j]==self.games[i] for j in ids):continue
            ids.append(i)
            if len(ids)>=4:break
        if not ids:return None,{}
        v=np.average(self.actions[ids],axis=0,weights=1/(d[ids]+.45))
        norm=float(np.linalg.norm(v))
        info=dict(neighbors=self.games[ids].tolist(),agreement=round(norm,4),nearest=round(float(d[ids[0]]),4))
        if norm<.2:return None,info
        return np.rint(256*v/norm).astype(int).tolist(),info
def train():
    import pandas as pd,json
    root=HERE.parents[1]/'local/farm_extract/v2'
    files=sorted(root.glob('*/orders_live.parquet'))
    d=pd.concat([pd.read_parquet(f) for f in files],ignore_index=True)
    assert len(files)==d.match.nunique()==15
    v=d[(d.t<0)&(d.order==1)&(d.hp>0)&(~d.queued)&(d.controlled==1)].copy()
    v['x']=(v.grid_x-128)*128;v['y']=(v.grid_y-128)*128
    # Keep only opening moves near the side-specific spawn. Filter literal click repeats.
    sign=2*v.side-1
    v=v[np.hypot(v.x-sign*6800,v.y-sign*5900)<2400].copy()
    v['bin']=np.floor(v.t*4).astype(int)
    v=v.drop_duplicates(['match','bin'],keep='last')
    speed=np.hypot(v.x_world-v.x,v.y_world-v.y)
    v['dx']=(v.x_world-v.x)/speed;v['dy']=(v.y_world-v.y)/speed
    v=v[(speed>=128)&(speed<12000)].copy()
    tr=v[v.fold!=0];te=v[v.fold==0]
    assert set(tr.match).isdisjoint(te.match)
    np.savez(HERE/'opening.npz',states=features(tr.x,tr.y,tr.hp,tr.mana),actions=tr[['dx','dy']].values,games=tr.match.values)
    policy=Policy();out=[]
    for a in te.itertuples():
        action,meta=policy.predict(a.x,a.y,a.hp,a.mana)
        def angle(z):return np.degrees(np.arccos(np.clip(np.dot(z,[a.dx,a.dy])/np.linalg.norm(z),-1,1)))
        out.append(dict(match=a.match,t=a.t,model=angle(action) if action else None,center=angle([-a.x,-a.y]),**meta))
    result=pd.DataFrame(out)
    result.to_csv(HERE/'opening_test.csv',index=False)
    v.to_csv(HERE/'opening_examples.csv',index=False)
    valid=result.dropna(subset=['model'])
    meta=dict(orders=len(d),train=len(tr),train_games=tr.match.nunique(),test=len(te),test_games=te.match.nunique(),scored=len(valid),median_deg=float(valid.model.median()),center_baseline_deg=float(valid.center.median()))
    print(meta)
    print(policy.predict(-7070,-6100,582,243))
    print(policy.predict(6680,5850,582,243))
    (HERE/'opening_metrics.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':train()
