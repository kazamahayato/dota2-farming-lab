from route33 import *
a=pd.read_csv(R0/'segments.csv')
me=pd.read_csv(R0/'meetings.csv')
b=a[a.group.isin(['冠绝','传奇'])&(a.same==1)&a.linked_lead.notna()].copy()
b['sync']=b.linked_lead-b.d;b['error']=abs(b.sync)
b['early_error']=abs(b.duration-b.d-b.first_dt)
b['diff']=abs(b.linked_dt-b.first_dt)
b['one']=b.rid.map(me[me.linked==1].groupby('rid').size())==1
dump(b,'sync')
tab=[]
for name,v in [('全部关联',b),('只有一次关联',b[b.one]),('首次与实际一致',b[b['diff']<.01]),('上轮',b[b.op==1]),('新增',b[b.op==0])]:
 d=v.groupby('group').agg(n=('rid','size'),games=('match','nunique'),time=('error','median'),within3=('error',lambda x:sum(x<=3)),dist=('linked_to_last','median'))
 d['per_game']=v.groupby(['group','match']).error.median().groupby('group').median()
 d['subset']=name;tab.append(d.reset_index())
dump(pd.concat(tab),'sync_checks')
