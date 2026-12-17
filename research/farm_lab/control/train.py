"""Fit replay-conditioned controls. Fold 0 is never used to fit."""
import numpy as np,pandas as pd,json,re,sys,hashlib
from pathlib import Path
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import balanced_accuracy_score
base=Path(__file__).resolve().parent
root=base.parents[1]
cache=root/'local/farm_extract/v2'
files=sorted(cache.glob('*/orders_live.parquet'))
d=pd.concat([pd.read_parquet(f) for f in files],ignore_index=True)
c=pd.concat([pd.read_parquet(f.with_name("choices.parquet")).assign(match=int(f.parent.name)) for f in files],ignore_index=True)
train=d[d.fold!=0].copy()
test=d[d.fold==0]
assert len(set(train.match))==11 and len(set(test.match))==4 and not set(train.match)&set(test.match)
meta={'train':sorted(set(train.match)),'test':sorted(set(test.match))}
src=[]
sys.path.insert(0,str(cache.parent/'lua_check'))
from lupa.lua51 import LuaRuntime
lua=LuaRuntime(unpack_returned_tuples=True)
def tree(name,frame,cols,depth,leaf):
    X=frame[cols].to_numpy(float);y=frame.label.to_numpy()
    fit=frame.match.isin(train.match).to_numpy()
    est=DecisionTreeClassifier(max_depth=depth,min_samples_leaf=leaf,random_state=12,class_weight='balanced').fit(X[fit],y[fit])
    t=est.tree_
    def code(k):
        if t.feature[k]<0:
            v=t.value[k][0]
            return 'return '+(str(v[1]/v.sum()) if name=='rank' else str(est.classes_[np.argmax(v)]))
        return 'if a['+str(t.feature[k]+1)+']<='+repr(float(t.threshold[k]))+' then '+code(t.children_left[k])+' else '+code(t.children_right[k])+' end\n'
    model='local function '+name+'(a) '+code(0)+' end\n'
    src.append(model)
    fn=lua.execute(model+'return '+name)
    xp=X[~fit]
    pred=est.predict_proba(xp)[:,1] if name=='rank' else est.predict(xp)
    check=np.array([fn(lua.table_from(row.tolist())) for row in xp])
    ok=np.isclose(pred,check)
    meta[name]=dict(features=cols,train=int(fit.sum()),test=len(ok),parity=int(ok.sum()),balanced_accuracy=round(balanced_accuracy_score(y[~fit],est.predict(xp)),5))
    assert ok.all(), (xp[~ok][:2],pred[~ok][:2],check[~ok][:2])
    return frame[~fit].assign(pred=pred)
c1=c[c.type=='T'].copy()
c1.target=c1.target.astype(int)
key=['match','tick','order','target']
c1=c1.drop_duplicates(key+['id'])
c1['ratio']=c1.hp/c1.mx
c1['label']=(c1.target==c1.id).astype(int)
c1=c1[(c1.kind!=2)|(c1.ratio<=.5)].copy()
# Pair each clicked creep with nearby alternatives. Exclude events with no choice.
r=c1[c1.order==4].copy()
grp=r.groupby(key)
r=r[(grp.label.transform('max')==1)&(grp.label.transform('size')>1)].copy()
r['gap']=r.distance-r.groupby(key).distance.transform('min')
r['extra']=r.hp-r.groupby(key).hp.transform('min')
res=tree('rank',r,['kind','distance','hp','mx','ratio','gap','extra'],7,40)
rg=res.groupby(key)
meta['rank'].update(events=rg.ngroups,top1_fractional=float((res.label*(res.pred==rg.pred.transform('max'))/(res.pred==rg.pred.transform('max')).groupby([res[k] for k in key]).transform('sum')).sum()/rg.ngroups),runtime_top1=float(res.sort_values(['pred','distance'],ascending=[False,True]).drop_duplicates(key).label.mean()),nearest=float(res.loc[rg.distance.idxmin()].label.mean()),minhp=float(res.loc[rg.hp.idxmin()].label.mean()))
# Replay decision for the next order when a creep is nearby. No idle samples.
s=c1.groupby(key).agg(near=('distance','min'),low=('hp','min'),count=('id','size'),lowfrac=('ratio','min')).reset_index()
s=s.merge(c1.loc[c1.groupby(key).distance.idxmin(),key+['kind','hp']],on=key)
s=s.merge(d[key+['t','mana','target_class']].drop_duplicates(key),on=key)
s=s[(s.t>=0)&((s.order!=4)|s.target_class.str.contains('Creep_',na=False))].copy()
s['label']=s.order
tree('orderPolicy',s,['near','low','count','lowfrac','kind','hp','mana'],7,35)
# Forecast whether the next 0.8 s includes a targeted creep attack.
s=s.sort_values(['match','tick','order']).copy()
s['future']=s.t.where(s.order==4).groupby(s.match).bfill()
s['label']=np.where(s.future-s.t<=.8,4,1)
tree("commit",s,['near','low','count','lowfrac','kind','hp','mana'],7,40)
# Store observed position actions as a side-aware nearest-neighbor model.
names={1:'move',3:'amove','CDOTA_Ability_AntiMage_Blink':'blink','CDOTA_Item_TeleportScroll':'tp'}
for order,name in names.items():
    v=train[(train.order==order) if isinstance(order,int) else (train.ability_class==order)].dropna(subset=['x_world','y_world']).copy()
    v['x']=(v.grid_x-128)*128;v['y']=(v.grid_y-128)*128
    v['dx']=v.x_world-v.x;v['dy']=v.y_world-v.y
    v=v[(np.hypot(v.dx,v.dy)>100)&(v.t>=0)&(~v.queued)]
    if name=='move':v=v.assign(bx=np.floor(v.x/256),by=np.floor(v.y/256)).drop_duplicates(['match','bx','by'])
    src.append('local '+name+'={\n'+''.join('{%d,%d,%d,%d,%d,%d},\n'%(a.x,a.y,a.x_world,a.y_world,a.side,a.mana) for a in v.itertuples())+'}\n')
    meta[name]=len(v)
def table(name,obj):
    def to(x):
        if isinstance(x,dict):return '{'+','.join('['+to(k)+']='+to(v) for k,v in x.items())+'}'
        if isinstance(x,(list,tuple)):return '{'+','.join(map(to,x))+'}'
        return json.dumps(x)
    src.append('local '+name+'='+to(obj)+'\n')
    meta[name]=obj
sk=train[train.order==11].copy()
sk['n']=sk.groupby('match').cumcount()+1
sk['skill']=sk.ability_class.str.split('_').str[-1].map(dict(ManaBreak='antimage_mana_break',Blink='antimage_blink',Counterspell='antimage_counterspell',ManaVoid='antimage_mana_void'))
table('skills',[a.skill.value_counts().to_dict() for _,a in sk.groupby('n')])
shop=pd.read_csv(base.parent/'item_timeline.csv')
shop=shop[(shop.source=='itemPurchases')&shop.match.isin(train.match)&(shop.sec<1200)]
ids={k:int(v) for k,v in re.findall(r'"(item_\w+)": (\d+)',(root/'local/src/items_constants.go').read_text())}
table('shop',{k:[count,ids[k]] for k,count in shop.item.value_counts().to_dict().items() if k in ids})
def counts(a):return a.value_counts().to_dict()
table('delivery',counts(c[(c.type=='C')&c.match.isin(train.match)].target.str.split('_').str[-1]))
# Learn the engine order and argument kind from replay actions for each ability/item.
casts=train[train.order.isin([5,6,7,8])&train.ability_class.notna()].copy()
casts['verb']=casts.ability_class.str.split('_').str[-1]
mapping={k:int(v.order.mode().iloc[0]) for k,v in casts.groupby("verb")}
for k,v in c[(c.type=='C')&c.match.isin(train.match)].groupby('target'):
    mapping[k.split('_')[-1]]=int(v.order.mode().iloc[0])
table('castOrders',mapping)
other=test[test.order.isin([5,6,7,8])&test.ability_class.notna()].copy()
yhat=other.ability_class.str.split('_').str[-1].map(mapping)
meta['cast_check']=dict(all=len(other),known=int(yhat.notna().sum()),correct=int((yhat==other.order).sum()))
refs=train[train.order.isin([14,15])].dropna(subset=['target_class'])
table('pickup',{k:int(v.order.mode().iloc[0]) for k,v in refs.groupby("target_class")})
table('usage',counts(train[train.order.isin([5,6,7,8,19])].ability_class.str.split('_').str[-1]))
table('slots',[(int(x),int(y)) for x,y in train[train.order==19].target.value_counts().items()])
# Attack-start waypoints, independent of local unit IDs.
att=train[(train.order==4)&train.target_class.str.contains('Creep_',na=False)&(train.t>60)]
att=att.assign(b=np.floor(att.t)).drop_duplicates(['match','b','target_class'])
coords=[[int((a.grid_x-128)*128),int((a.grid_y-128)*128),3 if 'Neutral' in a.target_class else 1,int(a.side),int(a.t)] for a in att.itertuples()]
src.append('local waypoints={\n'+''.join('{%d,%d,%d,%d,%d},\n'%tuple(a) for a in coords)+'}\n')
meta['waypoints']=len(coords)
table('orders',{int(k):v for k,v in counts(train.order).items()})
body=''.join(src)
meta['id']=hashlib.sha256(body.encode()).hexdigest()[:12]
(base/'model.lua').write_text('local modelID="'+meta['id']+'"\n'+body,encoding='ascii')
(base/'metrics.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
print(meta['id'],meta['rank'],meta['orderPolicy'],meta['slots'],meta['usage'])
