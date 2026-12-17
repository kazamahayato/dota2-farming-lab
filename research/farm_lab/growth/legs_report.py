from pathlib import Path
import pandas as pd
o=Path(__file__).parent/'oracle'
a=pd.read_csv(o/'legs_runs.csv',encoding='utf-8-sig')
q=pd.read_csv(o/'legs_half.csv')
h=q[(q.outside==0)&(q.lo==0)&(q.no==0)]
g=pd.read_csv(o/'legs.csv')
g=g[(g.same==True)&g.route.isin(['ED','DE'])]
g.to_csv(o/'legs_de.csv',index=False)
out=[]
for label,df in [('冠绝半区筛选',h),('冠绝半区且起点接近',h[h.close])]:
 out.append([label,len(df),df.lane.mean(),df.neutral.mean()])
for cap,df in a.groupby('cap'):
 out.append([f'AI {cap}',len(df)*6,df.lane14to20.mean()/6,df.neutral14to20.mean()/6])
r=pd.DataFrame(out,columns=['组别','分钟','兵线金每分钟','野怪金每分钟'])
r['合计']=r.iloc[:,2:4].sum(axis=1)
r['与首行差额']=r['合计']-r['合计'].iloc[0]
r.round(2).to_csv(o/'legs_results.csv',index=False,encoding='utf-8-sig')
print(r.round(2).to_string(index=False))
