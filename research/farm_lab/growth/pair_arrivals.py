from pathlib import Path
import pandas as pd
o=Path(__file__).parent/'oracle'
f=pd.read_csv(o/'finish_fixed.csv').set_index('run')
# POST and MIN read from farm_finish console. No interpolation before 840.
late={2:(868,2590,[3,3,4,7,3,0]),5:(1063,2689,[4,3,10,0,4,3])}
segments=[]
for i,(l,n,c) in late.items():
 a=f.loc[i]
 segments.extend([[i,600,840,int(a.lh)-sum(c),int(a.lane)-l,int(a.neutral)-n],[i,840,1200,sum(c),l,n]])
s=pd.DataFrame(segments,columns='run start end lh lane neutral'.split())
s['gold']=s.lane+s.neutral
assert (s.groupby('run').gold.sum()==f.loc[[2,5],'total']).all()
s.to_csv(o/'pair_periods.csv',index=False)
print(s)
# Successful lane segments only. x,y hero at first damage, approx. Last two columns are straight displacement and cooldown resets from last productive stop.
v=pd.DataFrame([
[2,858.3,862,864.1,867.3,3,-6030,4580,2061,1],
[2,951.3,953,953,959.3,3,-6060,4270,1284,1],
[2,985.5,986.3,986.3,990.1,4,-5980,4120,1500,1],
[2,1025.8,1034.4,1035.1,1037.7,3,-4290,6030,3735,1],
[2,1037.7,1038.5,1041.5,1045.4,4,-5690,5270,1100,1],
[2,1107.5,1111.4,1112.1,1114.9,3,-5970,4780,2187,1],
[5,887.8,889.1,892.5,895.3,4,-6030,4440,1291,1],
[5,926.6,927.4,928.1,931.2,3,-6040,4260,1113,1],
[5,987.5,993.5,993.5,1010.6,10,-6020,4540,1878,0],
[5,1102.6,1108.1,1108.1,1113.7,4,-5800,4750,1787,0],
[5,1172.5,1174.2,1174.8,1176.8,3,-6050,4270,1283,1]
],columns='run previous_last hit first last kills x y displacement blink'.split())
v['to_hit_s']=(v.hit-v.previous_last).round(1)
for i,(_,_,counts) in late.items():
 g=v[v.run==i]
 assert list(g.groupby(g['first']//60).kills.sum().reindex(range(14,20),fill_value=0))==counts
 print(i,g.displacement.median(),g.to_hit_s.median(),g.kills.sum(),g.blink.sum())
v.to_csv(o/'pair_arrivals.csv',index=False)
