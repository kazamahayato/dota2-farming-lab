from transition import *
from scipy.stats import rankdata
z=pd.read_csv(R/'segments.csv')
d=z.query('waves==1').copy()
assert len(d)==405
d['proxy']=d[['illusion','summon']].max(axis=1)
d['body']=(d.proxy==0)&(d.dead==0)&(d.remote==0)
d['quiet']=d.body&(d.pvp==0)
d['span']=d.out_path+d.back_path
d['direct']=d.camp_out+d.camp_back
d['minute_bin']=d.minute//10
d['net_k']=d.nw/1000
d['end30']=d.gap<=30
d['over60']=d.gap>60
d['under10']=d.gap<=10
d['near_lane']=d.lane_at_end<=16
d['phase30']=d.phase//5
d['low']=d.group.isin(['传奇','万古'])
d['label']=np.select([d.proxy==1,d.dead==1,d.remote==1,d.pvp==1],['proxy','death','remote','combat'],default='quiet')
d['path_ratio']=d.span/(d.out_dist+d.back_dist).clip(lower=1)
d['out_speed']=d.out_path/d.to_j;d['back_speed']=d.back_path/d.back
def sub(a):return a.groupby('group')
def table(a,cols,kind='median'):
 return getattr(sub(a)[cols.split()],kind)().loc[G].round(2)
if __name__=='__main__':
 print(pd.crosstab(d.group,d.label))
 for l,x in [('all',d),('noProxy',d[d.proxy==0]),('body',d[d.body]),('quiet',d[d.quiet])]:
  print(l,sub(x).size().loc[G].tolist())
  print(table(x,'gap to_j in_j back camp_out camp_back out_path back_path out_wait out_finish back_wait back_finish').to_string())
 print(table(d,'proxy dead remote pvp return_same near_lane end30 over60 under10','mean').to_string())
 print(d.groupby(['group','hero']).agg(n=('gap','size'),proxy=('proxy','sum'),med=('gap','median'),body=('body','sum'),quiet=('quiet','sum')).round(1))
 write(d,'one_wave')
