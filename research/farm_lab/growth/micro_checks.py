import pandas as pd,numpy as np
p=pd.read_csv('oracle/micro_pairs.csv')
p['early']=p.ai_game==2
p['small']=~p.pro_items.str.contains('corrosion|wraith_band|diadem|bracer|slippers|orb_of_frost')
p['equal']=p.ai_level.eq(p.pro_level)
p['near']=p.small&p.equal&p.pro_ench.eq('eitem_enhancement_alert')
for name,d in [('all',p),('no_stat_items',p[p.small]),('close',p[p.near]),('second',p[p.early]),('no_mud',p[~p.ai_combo.str.contains('mud')])]:
 m=d.groupby('i').mean(numeric_only=True)
 print(name,len(m),m[['ai_sec','pro_sec','ai_sw','pro_sw','delta','more','pacecost']].mean().round(3).to_dict())
print(p[p.near][['ai_game','ai_run','ai_level','pro_match','pro_items','pro_t','pro_sec','ai_sec','pro_sw','ai_sw']].round(2).to_string(index=False))
