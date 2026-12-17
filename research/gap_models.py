from gapcheck import *
import statsmodels.formula.api as sm
def stats():
 h=p.copy()
 for k,b in h.groupby('match'):
  s=int(next(r['slot'] for r in games if int(r['match'])==k))
  m=json.load(open(f'local/games/{k}.json','rb'))
  hits=np.unique([i['t'] for i in pvp(m) if s in (i['a'],i['v'])])
  for i,r in b.iterrows():
   for name,t in [('start',r.pre_last),('exit',r.j_last)]:
    h.loc[i,name+'_around']=int(((hits>=int(t)-5)&(hits<=int(t)+4)).any())
   u=hits[(hits>=int(r.pre_last))&(hits<=int(r.post_first))]
   h.loc[i,'damage_seconds']=len(u)
   if len(u):h.loc[i,'after_contact']=r.post_first-u[-1]
 h['mismatch']=h['return_same']==0
 h['fresh_any']=h.fresh>0
 h['delta']=h.span-h.trip
 write(h,'contrast')
 z=h[h.clear]
 print(z.groupby(['group','pvp','return_same']).gap.agg(['size','median','mean']).round(1))
 print(z.groupby(['group','pvp'])[['damage_seconds','after_contact','delta','back_arrive','back_near_time','out_arrive','out_near_time']].median().round(1).to_string())
 print(z.groupby(['group','start_around']).gap.agg(['size','median']))
 print(z.groupby(['group','exit_around']).back.agg(['size','median']))
 print(z.groupby('group').agg({'pvp':'mean','start_around':'mean','exit_around':'mean','return_same':'mean','phase_sin':'mean','phase_cos':'mean'}))
 res=[]
 for case,y in [('raw',h),('local',z),('quiet',z[z.alone]),('contact',z[z.pvp==1])]:
  for step,formula in enumerate(['hero','hero+minute+net_k+neutral_kills+j_gold','hero+minute+net_k+neutral_kills+j_gold+trip+return_same','hero+minute+net_k+neutral_kills+j_gold+trip+return_same+phase_sin+phase_cos+lane_at_end']):
   v=y.dropna(subset=['trip','return_same']) if step>=2 else y
   fit=sm.wls('np.log(gap) ~ high+'+formula,v,weights=1/v.groupby('match').match.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':v.match},use_t=True)
   res.append([case,step,len(v),v.match.nunique(),*list(100*(np.exp(np.array([fit.params.high,*fit.conf_int().loc['high']]))-1))])
 w=pd.DataFrame(res,columns=['case','step','N','games','pct','low','hi']);write(w,'regression');print(w.round(1).to_string(index=False))
 for g in [h,z,z[z.alone],z[z.pvp==1]]:
  print('leave',np.round(np.percentile([g[(g.match!=m)&(g.high==0)].gap.median()-g[(g.match!=m)&(g.high==1)].gap.median() for m in h.match.unique()],[0,100]),1))
if __name__=='__main__':stats()

