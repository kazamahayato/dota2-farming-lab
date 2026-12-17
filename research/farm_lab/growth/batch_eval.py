from pathlib import Path
import pandas as pd,numpy as np,json,math
b=Path(__file__).resolve().parent
o=b/'oracle';root=b.parents[1]/'local'
slots=pd.concat([pd.read_csv(f,usecols=['match','slot']) for f in [b.parent/'opponent/matches.csv',root/'route_bc/extra.csv']]).set_index('match').slot.to_dict()
q=pd.read_csv(b/'audit_minutes.csv').query('t>=840').copy()
r=pd.read_csv(o/'hp.csv')
q['ref']=q.t.map(r.groupby((r.end-.001)//60*60).gain.sum())
q['income']=q.lane+q.neutral
q['win']=q.income>q.ref
q['diff']=q.income-q.ref
events=pd.read_csv(o/'events.csv')
s=pd.read_csv(o/'sites.csv')
sites={(a.x,a.y):a.site for a in s.itertuples()}
records=[]
for mid,g in q.groupby('match'):
 p=root/'benchBatch'/f'{mid}.txt'
 if not p.exists():continue
 d=pd.read_csv(p,sep=' ',names='w t owner birth x y kill died gold species'.split())
 d['end']=np.where(d.t>0,d.t,np.where(d.kill>0,d.kill,np.where(d.died>0,d.died,1205)))
 for (x,y),c in d.groupby(['x','y']):
  x,y=(x-128)*128,(y-128)*128
  if not (c.owner==slots[mid]).any():continue
  c=c.copy()
  parents=c[c.species=='mud_golem']
  c['raw_birth']=c.birth
  for j,h in c[c.species=='mud_golem_split'].iterrows():
   distances=(parents.end-h.birth).abs()
   if len(distances) and distances.min()<.6:
    c.loc[j,'birth']=parents.loc[distances.idxmin(),'birth']
   else:
    c.loc[j,'birth']=float('nan')
  c=c.dropna(subset=['birth'])
  life=c.groupby((c.birth/60).round()).agg(open=('birth','min'),close=('end','max'))
  for a in c[(c.owner==slots[mid])&(c.t>820)].itertuples():
   epoch=round(a.birth/60)
   other=life[life.index!=epoch]
   cross=other[(other.open<a.t)&(other.close>a.birth)]
   records.append(dict(match=mid,t=a.t,x=x,y=y,site=sites.get((x,y),'X'),birth=a.birth,raw_birth=a.raw_birth,unit=a.species,gold=a.gold,overlap=len(cross)>0,others=','.join(map(str,cross.index)),batch_size=(c.birth.sub(a.birth).abs()<1).sum()))
k=pd.DataFrame(records)
k.to_csv(o/'batch_kills.csv',index=False)
for i,a in q.iterrows():
 c=k[(k.match==a.match)&(k.t>=a.t-.1)&(k.t<a.t+59.9)]
 q.loc[i,['stack','covered','outside','stkg','paid']]=[int(c.overlap.any()),len(c),int((c.site=='X').any()),c[c.overlap].gold.sum(),c.gold.sum()]
q['verified']=(q.covered==q.N)&(q.paid==q.neutral)&(q.both==0)
q['ok']=q.verified&(q['stack']==0)
q.to_csv(o/'batch_minutes.csv',index=False)
for a in [q,q[q.win],q[q.ok],q[q.ok&q.win],q[q.ok&q.win&(q.outside==0)]]:
 print(len(a),a['match'].nunique(),a[['stack','verified','income','ref','lane','neutral','L','N','diff']].mean().round(2).to_dict())
print(q[q.win][['stack','verified','outside']].value_counts())
print(q[q.win&(q['stack']==1)][['match','t','neutral','stkg','diff']])
print(q[q.win&q.ok&(q.outside==0)][['match','t','L','N','diff']])
