from return_lane import *
z=pd.DataFrame([w for r in games for w in trace(r,True)]);savev(z,'all_choices')
q=pd.read_csv(V/'opportunity.csv')
print(q.merge(z,on=['match','t'],how='left',suffixes=['','_2']).eval('next_s-next_s_2').describe())
print(z.groupby('group').agg(n=('match','size'),ok=('next_s','count'),games=('match','nunique'),den=('den2','sum'),j=('next_gold',lambda x:(x>0).sum()),s=('next_s','median'),wild=('next_gold','median'),eff=('gold_per_min','median'),j60=('j60','median'),all60=('both60','median'),under5=('next_s',lambda x:(x<5).sum())))
for c in [z,z[z.contact==0]]:
 print(c[c.group=='传奇'].groupby('den2').agg(n=('t','size'),s=('next_s','median'),j=('next_gold','median'),eff=('gold_per_min','median'),j60=('j60','median'),all60=('both60','median')))
print(z[z.next_s<5][['match','t','next_s','lane','next_lane','hero']])
