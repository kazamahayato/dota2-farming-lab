from solve import *
v=pd.read_csv(out/'value.csv')
def costs(post,scale):
 r=v[(v.post==post)&(v.key!='X')].copy()
 # shrink per-site aggregate damage rate towards pooled rate
 pooled=np.where(r.key=='L',r.dps,403 if post else 158)
 rate=(r.num*r.dps+15*pooled)/(r.num+15)
 secs=(r.hp*(r.work/r.hp)/rate-.65)*scale+.65
 r['model_sec']=secs.round().astype(int)
 r.to_csv(out/('post' if post else 'pre').__add__('.csv'),index=False)
 return r.model_sec.tolist()+[int(r.model_sec.iloc[-1])]
p=costs(True,1.27)
cfg=dict(Pre=costs(False,1),Post=p,Late=np.rint(np.array(p)*.9).astype(int).tolist())
print(cfg,flush=True)
def test(name,**kw):return solve('hp'+name,**(cfg|kw))
if __name__=='__main__':
 rows=[]
 for name,kw in [('',{}),('_miss',dict(lane=128)),('_buy',dict(Fixed=999)),('_slow',dict(Scale=1.3)),('_short',dict(window=5)),('_far',dict(loc=(-4450,5750))),('_two',dict(lane=86)),('_nostack',dict(Stack=0))]:
  rows.append(test(name,**kw))
  pd.DataFrame(rows).to_csv(out/'hp_tests.csv',index=False)

