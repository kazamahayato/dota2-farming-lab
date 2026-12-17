from rescan_stats import *
import statsmodels.formula.api as smf
from scipy.stats import spearmanr
def locate(x):
 rows=[]
 for r in games:
  k=int(r['match']);s=int(r['slot']);pos=herotrack(k)
  places=defaultdict(set)
  for l in Path(f'local/waves/{k}.txt').read_text().splitlines():
   u=l.split()
   if u[0]=='W' and int(u[2])==s:places[float(u[1])].add(tuple(map(int,u[4:6])))
  lives=defaultdict(list)
  for l in Path(f'local/life/{k}.txt').read_text().splitlines():
   u=l.split()
   if u[-1]!='mud_golem_split':lives[tuple(map(int,u[1:3]))].append((float(u[3]),float(u[4]) or 1e5))
  for z in x[(x.match==k)&(x.kind=='LJ')].itertuples(index=False):
   t=z.t;target=places[z.b]
   if len(target)!=1:continue
   c=next(iter(target));p=pos(t)[s];q=np.array(c)+.5
   live=[key for key,v in lives.items() if any(i<=t<j for i,j in v)]
   ds=norm(np.asarray(live)+.5-p);di=norm(q-p)
   pre=pos(t-2)[s];post=pos(t+2)[s]
   rows.append(dict(**z._asdict(),px=p[0],py=p[1],cx=c[0],cy=c[1],target=di,nearest=ds.min(),present=c in live,
     extra=di-ds.min() if c in live else np.nan,closest=float(di<=ds.min()+.001) if c in live else np.nan,
     progress=di-norm(q-post) if z.gap>=2 and post[0]>0 else np.nan,before=norm(q-pre)-di if pre[0]>0 else np.nan))
 return pd.DataFrame(rows)
def windows(v):
 keep=moving(v.alive,10)==10
 l=moving(v.lane_lh,10)[keep];j=moving(v.wild_lh,10)[keep];ok=(l+j)>=3
 return pd.Series(dict(lonly=(ok&(j==0)).mean(),jonly=(ok&(l==0)).mean(),mixed=(ok&(l*j>0)).mean(),blocks=(v.lh.values.reshape(-1,10).sum(axis=1)>=3).mean()))
def evaluate():
 b=pd.read_csv(O/'transition_game.csv')
 d=b.query('start==600').copy().set_index('match')
 x=pd.read_csv(O/'transitions.csv');x=x[x.start.eq(600)&x['switch']&x.clean]
 y=locate(x);save(y,'to_camp')
 print('mapped',len(y),len(x[x.kind=='LJ']))
 cols='target nearest present extra closest before progress'.split()
 d=d.join(y.groupby('match')[cols].mean().add_prefix('mean_')).join(y.groupby('match')[cols].median())
 for kind,v in x.groupby('kind'):
  for suf,z in [('',v),('_quiet',v[v.pvp.eq(0)])]:
   d=d.join(z.groupby('match')[['gap','first_to_hit','hit_to_kill','direct','walk','path']].median().add_prefix(kind+suf+'_'))
 d=d.join(a.query('600<=t<1200').groupby('match')[['alive','lane_lh','wild_lh','lh']].apply(windows))
 d['volume']=d.real_rate/d.alive;d['edge_volume']=d.edges/d.alive/10
 d['fast_share']=d['count']/d['switches']
 save(d.reset_index(),'verification_game')
 print(d.groupby('group').median(numeric_only=True).loc[order].T.iloc[38:].round(3).to_string())
 q=d[d.code<4].copy();pool=[]
 for field in ['verified8','verified10','verified12','verified15','verified20','verified25','verified30','quiet','rate','fraction','quick_fraction','productive10','blocks','mixed','lonly','jonly','LJ_gap','JL_gap','LJ_first_to_hit','LJ_direct','LJ_hit_to_kill','mean_closest','target','nearest','extra','before','progress','volume']:
  for cov in ['','+nw','+volume','+volume+nw','+edge_volume']:
   fit=smf.ols(field+'~code+hero'+cov,q).fit(cov_type='HC3',use_t=True)
   pool.append(dict(field=field,cov='hero'+cov,n=fit.nobs,coef=fit.params['code'],p=fit.pvalues['code'],lo=fit.conf_int().loc['code',0],hi=fit.conf_int().loc['code',1]))
 out=pd.DataFrame(pool);save(out,'sensitivity')
 print(out.pivot(index='field',columns='cov',values='p').round(4).to_string())
 print(out.query("field=='verified15'").to_string(index=False))
 print(d[d.group.isin(['传奇','冠绝'])].groupby(['hero','group'])[['verified15','LJ_first_to_hit','LJ_hit_to_kill','LJ_direct','target','nearest','mean_closest','progress']].median().round(2).to_string())
if __name__=='__main__':evaluate()

