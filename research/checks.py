from explore import *
from scipy.stats import spearmanr
def rho(a,col,controls=[]):
 vals=[]
 for _,b in a.groupby('hero'):
  r=rankdata(b[[col,'rank']+controls],axis=0)
  if controls:
   x=np.c_[np.ones(len(b)),r[:,2:]]
   r=r[:,:2]-x@np.linalg.lstsq(x,r[:,:2],rcond=None)[0]
  vals.append(np.corrcoef(r[:,:2].T)[0,1])
 return np.mean(vals)
def check():
 z=pd.read_csv(O/'features.csv');a=z[z.period=='mid'].copy();a['rank']=a.group.map(G.index)
 e=pd.read_csv(P/'links/edges.csv');e=e[(e.t0>=600)&(e.t1<1200)]
 a['share']=a.jungle/a.gpm
 a['scaled']=a.live_gap25*a.alive_nodes/60
 a['same']=a.match.map(e[e.length==0].groupby('match').dt.quantile(.25))
 for v,lab in [(13,'lane_only'),(14,'jg_only')]:
  a[lab]=a.match.map(e[(e.kind0==v)&(e.kind1==v)].groupby('match').dt.quantile(.25))
 a['sub1']=a.match.map(e.assign(b=e.dt<=1).groupby('match').b.mean())
 a['income10']=a.match.map({r.match:json.load(open(f'local/games/{r.match}.json','rb'))['players'][r.slot]['stats']['networthPerMinute'][10] for r in M.itertuples()})
 for g in [5,4]:
  b=a[a['rank']<g]
  print(g,'rho',[(lab,round(rho(b.dropna(subset=[lab]),lab),3)) for lab in ['live_gap25','scaled','same','lane_only','jg_only','sub1','income10']])
  print('adjust',[(v,round(rho(b,'live_gap25',v),3)) for v in [['share'],['alive_nodes'],['income10'],['alive_nodes','share','income10']]])
  print('leave person',np.round(np.percentile([rho(b[b.person!=p],'live_gap25') for p in b.person.unique()],[0,100]),3))
 print(a.groupby('group')[['live_gap25','scaled','same','lane_only','jg_only','sub1','income10','alive_gpm']].median().loc[G].round(3).to_string())
 print(a[a.person.duplicated(False)][['person','hero','group']])
 save(a,'mid_checks')
if __name__=='__main__':check()
