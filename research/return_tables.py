from return_lane import *
z=pd.read_csv(V/'outcomes.csv')
v=z[z.clear_low==1].copy();b=pd.read_csv(V/'all_choices.csv')
c=b.merge(v,on=['match','t'],suffixes=['','_prior'])
assert len(c)==len(v)==89 and np.allclose(c.next_s,c.next_s_prior) and (c.next_gold==c.next_gold_prior).all()
summary=[];check=[]
for r in games:
 k=int(r['match']);s=int(r['slot'])
 lines=[l.split() for l in Path(f'local/waves/{k}.txt').read_text().splitlines() if l.startswith('W ')]
 raw=[(float(a[1]),int(a[8])) for a in lines if int(a[2])==s]
 for e in v[v.match==k].itertuples():
  gold=sum(g for dt,g in raw if e.t+.0015<dt<e.next_t-.0015)
  check.append(dict(match=k,t=e.t,log=e.next_gold,entity=gold,delta=e.next_gold-gold))
a=pd.DataFrame(check);print(a[a.delta!=0]);savev(a,'audit')
for label,x in [('opportunity',v),('quiet',v[(v.died==0)&(v.contact==0)]),('same_first',v[v.return_same==1]),('all',b),('all_wild',b[b.next_gold>0]),('all_prior',z)]:
 w=x.groupby('group').agg(n=('match','size'),games=('match','nunique'),time=('next_s','median'),gold=('next_gold','median'),kills=('next_creeps','median'),camps=('next_camps','median'),same=('return_same','sum'),same_time=('same_s','median'),same_gold=('same_gold','median'),gold60=('both60','median')).loc[order]
 w['sample']=label;summary.append(w.reset_index())
savev(pd.concat(summary),'groups')
def tm(t):return f'{int(t//60):02d}:{t%60:05.2f}'
for file,src in [('接线明细',v),('全部清线机会',b)]:
 a=src.copy();a['seg']=a.group.map(order.index);a=a.sort_values(['seg','match','t'])
 for col in ['t','next_t','same_t']:a[col]=a[col].map(tm)
 for col in ['lane','next_lane']:a[col]=a[col].map({'top':'上','mid':'中','bot':'下'})
 for col in ['contact','died','den2']:a[col]=a[col].map({0:'否',1:'是'})
 fields='group hero match t lane x y den2 next_t next_lane x1 y1 next_s next_gold next_creeps next_camps lh_s same_t same_s same_gold j60 l60 both60 contact died'.split()
 a=a[fields].round(2);a.columns='分段 英雄 比赛编号 最后正补 原路 起点X 起点Y 两秒内反补 接线时间 接线分路 接线X 接线Y 间隔秒 野怪金币 野怪只数 营地数 距下次正补秒 原路再接时间 原路间隔秒 原路再接前野怪金币 后60秒野怪金币 后60秒兵线金币 后60秒合计 中途本人交战 中途死亡'.split()
 a.to_csv(V/(file+'.csv'),index=False,encoding='utf-8-sig')
print(v.groupby('group').agg(amp=('match','size'),n=('match','nunique')))
