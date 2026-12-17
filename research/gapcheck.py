from compare import *
import statsmodels.formula.api as sm
d['max_dist']=d[['d0','d1','d2','d3']].max(axis=1,skipna=False)
d['clear']=(d.proxy==0)&(d.max_dist<=10)&(d.dead==0)
d['alone']=d.clear&(d.pvp==0)
d['suspect']=(d.proxy==1)|(d.max_dist>10)
d['phase_sin']=np.sin(2*np.pi*d.pre_phase/60);d['phase_cos']=np.cos(2*np.pi*d.pre_phase/60)
d['trip']=d.unit_out+d.unit_back
d['high']=d.group.eq('冠绝').astype(int)
d['short10']=d.gap.le(10)
d['small']=d.pre_last.between(600,1200)
d['sid']=np.select([d.suspect,d.dead==1,d.max_dist.isna(),d.pvp==1],['remote','death','unknown','contact'],default='no contact')
pair=['冠绝','传奇'];p=d[d.group.isin(pair)]
def report():
 tables=[];cases={'all':d,'no_two_games':d[~d.match.isin([9143741984,9143779297])],'no_proxy':d[d.proxy==0],'local':d[d.clear],'no_contact':d[d.alone],'with_contact':d[d.clear&(d.pvp==1)],'600_1200':d[d.mid],'no_ill_or_far':d[~d.suspect]}
 for k,x in cases.items():
  y=x.groupby('group').agg(n=('gap','size'),games=('match','nunique'),median=('gap','median'),mean=('gap','mean'),out=('to_j','median'),inside=('in_j','median'),back=('back','median'),gold=('j_gold','median'),rate30=('end30','mean'))
  y['per_match']=x.groupby(['group','match']).gap.median().groupby(level=0).median()
  y['case']=k;tables.append(y.reset_index())
 a=pd.concat(tables);write(a,'samples')
 print(a[a.group.isin(pair)][['case','group','n','games','median','mean','per_match']].round(1).to_string(index=False))
 print(pd.crosstab(p.group,p.sid))
 print(p[p.short10].groupby('group').agg(n=('gap','size'),suspect=('suspect','sum'),proxy=('proxy','sum')))
 for mask in [d.clear,d.alone]:
  print(table(d[mask],'gap to_j in_j back trip span out_wait out_finish back_wait back_finish lane_at_end nw j_gold').to_string())
 print('hero comparisons')
 print(p.groupby(['group','hero']).gap.median().to_string())
 print(p[p.alone].groupby(['group','hero']).gap.agg(['size','median']).to_string())
 write(d,'single')
if __name__=='__main__':report()
