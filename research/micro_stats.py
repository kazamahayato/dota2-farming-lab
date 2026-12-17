from micro_events import *
import statsmodels.formula.api as sm
def output(d,n):d.to_csv(O/(n+'.csv'),index=False,encoding='utf-8-sig',float_format='%.5f')
def run():
 d=pd.read_csv(O/'pairs.csv')
 assert d.match.nunique()==45
 base=d[d.hero_dist.notna()].copy()
 base['risk']=(base.low>0).astype(int);base['rate']=base['rank']/4
 base['minute']=base.t//60;base['zone']=pd.cut(base.axis,[-100,0,1/3,2/3,1,100],labels=False)
 base['foe10']=(base.foe<10).astype(int);base['mate10']=(base.mate<10).astype(int)
 base['range']=base.hero_dist.clip(upper=10)
 base['packed']=base.enemy_n.ge(3)
 a=base[base.period==1].copy()
 print('coverage',d.groupby('period').size(),base.groupby('period').size())
 print('quick',a.groupby('quick')[['hero_dist','hero_gap','kill_gap','low_to_hit','ally_n','enemy_n']].median().to_string())
 print(a.groupby('group')[['risk','quick','packed','enemy_n','ally_n','foe10','mate10','range']].mean().round(3).loc[G].to_string())
 print(base.groupby(['period','risk','group']).quick.agg(['mean','sum','size']).round(3))
 print('radius',a[a.quick==1].kill_gap.dropna().le(3).mean())
 models=[]
 for sample,u in [('all',a),('ladder',a[a['rank']<4]),('single',a[(a.multi==1)&(a.candidates==1)&(a.hero_dist<=8)])]:
  for name,extra in [('base',''),('space',' + C(lane)+C(zone)+both+range+mate10+foe10+ally_n+enemy_n'),('hp',' + C(lane)+C(zone)+both+range+mate10+foe10+ally_n+enemy_n+risk+low'),('gold',' + C(lane)+C(zone)+both+range+mate10+foe10+ally_n+enemy_n+risk+low+gold_hero')]:
   x=u.dropna(subset=['gold_hero','zone']).copy()
   fit=sm.wls('quick ~ rank+C(hero)+C(minute)'+extra,x,weights=1/x.groupby('match').match.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':x.person})
   models.append([sample,name,len(x),fit.params['rank'],*fit.conf_int().loc['rank']])
 models=pd.DataFrame(models,columns=['sample','model','n','slope','lower','upper'])
 output(models,'models');print(models.round(3).to_string(index=False))
 for name,cols in [('stage',['period','group','risk']),('lanes',['period','group','lane','zone']),('hero',['period','hero','group','risk']),('health',['period','group','enemy_n','risk'])]:
  output(base.groupby(cols).quick.agg(['size','sum','mean']).reset_index(),name)
 output(base.groupby(['match','person','hero','group','period']).agg(n=('quick','size'),quick=('quick','mean'),low=('risk','mean'),crowded=('packed','mean'),distance=('hero_dist','median')).reset_index(),'matches')
if __name__=='__main__':run()
