from pathlib import Path
import pandas as pd,json
b=Path(__file__).resolve().parent
s=(b/'two01.csv').read_text().splitlines()
cols='type i t end first second x y count reward lane jungle skip key g sec delta origin value explore roll'.split()
a=pd.DataFrame([r.split(',') for r in s if r.startswith('A,')],columns=cols)
for c in set(cols)-set('type first second key origin'.split()):a[c]=pd.to_numeric(a[c])
a['dt']=a.end-a.t
a['pair']=a['first'].str[0]+a.second.str[0]
print(s[-1])
print(a.groupby('pair').agg(n=('i','size'),sec=('dt','sum'),g=('reward','sum'),lane=('lane','sum'),wild=('jungle','sum'),skip=('skip','sum')))
print(a[['dt','reward','lane','jungle','skip','explore']].sum(),a.dt.median(),a.dt.min(),a.dt.max())
print('skips excluding exploration',a[a.explore==0].skip.sum())
print(a[['t','dt','first','second','reward','lane','jungle','roll']].tail(8).to_string(index=False))
if not s[-1].startswith('Z,'):quit()
k='n skip keep changed single gold lane jungle bf earned passive edge clip guard level'.split()
z=dict(zip(k,map(float,s[-1].split(',')[1:16])))
assert z['n']==len(a) and z['gold']==a.reward.sum() and z['jungle']==a.jungle.sum() and z['lane']==a.lane.sum()
assert (a.t.values[1:]==a.end.values[:-1]).all() and abs(a.dt.sum()-600)<.5
z['gpm']=(z['earned']+z['passive'])/10
print(z)
print('zero',len(a[a.reward==0]),'model:')
model={}
for key,d in a.groupby('key'):
 r=d.iloc[-1]
 model[key]=dict(n=int((d.end<1200).sum()),g=float(r.g),s=float(r.sec))
v={k:float(d.iloc[-1].value) for k,d in a.groupby('origin')}
print(model)
(b/'two01.json').write_text(json.dumps(dict(result=z,model=model,V=v),indent=2))
a.to_csv(b/'two_steps.csv',index=False)

