from solve import *
v=pd.read_csv(out/'route_legs.csv')
z=v[v.valid&v.full&v.model_sec.notna()].copy()
cfg=json.loads((out/'hp.json').read_text())
def adapt(a):return [round(.65+(x-.65)/1.27) if j<11 else x for j,x in enumerate(a)]
for key in ['Post','Late']:cfg[key]=adapt(cfg[key])
z['control']=[cfg['Post' if t<1020 else 'Late'][ord(x)-65] for t,x in zip(z.minute,z.site)]
z.to_csv(out/'matched_camps.csv',index=False)
print(z.groupby('win')[['sec','model_sec','control']].mean(),z[['sec','model_sec','control']].mean())
print(cfg)
solve('batch_control',Pre=cfg['Pre'],Post=cfg['Post'],Late=cfg['Late'],Stack=0)
q=pd.read_csv(out/'batch_minutes.csv')
r=pd.read_csv(out/'batch_control.csv')
q['alternative']=q.t.map(r.groupby((r.end-.001)//60*60).gain.sum())
print(q[q.ok][['ref','alternative','income']].mean())
print(q[q.ok&(q.outside==0)][['ref','alternative','income']].mean())
q.to_csv(out/'compare_control.csv',index=False)
