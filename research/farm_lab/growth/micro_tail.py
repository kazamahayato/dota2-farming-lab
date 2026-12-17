import pandas as p,numpy as np
a=p.read_csv('oracle/micro_pairs.csv',dtype={'ai_splash':str})
d=a[a.ai_game==2].copy()
for pref in ['ai','pro']:
 v=d[pref+'_splash'].map(lambda s:[int(i)-1 for i in str(s)] if pref=='ai' else list(map(int,s.split(','))))
 for name,func in [('solo',lambda x:x.count(0)),('tail',lambda x:len(x)-len(''.join(map(str,x)).rstrip('0'))),('three',lambda x:sum(x[:3])),('total',sum),('multi',lambda x:len(x)-x.count(0))]:
  d[pref+name]=v.map(func)
m=d.groupby('i').mean(numeric_only=True)
print(m.filter(regex='solo|tail|three|total|multi').mean())
print(m[['ai_run','aitail','protail','ai_sw','pro_sw']].round(2))
m.to_csv('oracle/micro_tail.csv')
