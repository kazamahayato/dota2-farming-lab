from pathlib import Path
import pandas as pd,numpy as np
o=Path(__file__).resolve().parent/'oracle'
a=pd.concat([pd.read_csv(o/('focus_'+f+'.csv')).assign(batch=f) for f in ['first','mid']],ignore_index=True)
assert len(a)==60 and not a.duplicated(['id','batch']).any()
a['kit']=(a.id-1)%10+1
a['layout']=(a.id-1)//10
a['saved']=a.old_s-a.new_s
a['hits_saved']=a.old_hits-a.new_hits
a['tail_saved']=a.old_tail-a.new_tail
a['old_gap']=a.old_s/(a.old_hits-1)
a['new_gap']=a.new_s/(a.new_hits-1)
a['from_hits']=a.hits_saved*(a.old_gap+a.new_gap)/2
a['from_gap']=a.saved-a.from_hits
g=a.groupby('kit').mean(numeric_only=True)
g['name']=['幽魂','巨魔','熊怪','大蛙','小萨特','鹰身女妖','大萨特','海象','半人马','狼群']
g=g.drop(columns=['old_tail','new_tail','tail_saved','layout','id'])
g.to_csv(o/'focus_kits.csv')
print(g[['name','saved','hits_saved']].round(3))
print(a.groupby('batch').mean(numeric_only=True).T.round(4))
print(a.mean(numeric_only=True).round(4))
print('wins per kit',sum(g.saved>0))
print('cases within .1s',sum(a.saved.abs()<=.1001))

ref=pd.read_csv(o/'focus_summary.csv').set_index('test')
for batch,d in a.groupby('batch'):
 for prefix in ['old','new']:
  assert abs(d[prefix+'_hits'].mean()-ref.loc[batch,prefix+'_hits'])<.001
  assert abs(d[prefix+'_s'].mean()-ref.loc[batch,prefix+'_attack_s'])<.01
print(ref.mean(numeric_only=True))
