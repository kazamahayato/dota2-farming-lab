from cycles import *
a=pd.read_csv(Q/'cycles.csv')
b=a[(a.tie==0)&(a.unmapped==0)].copy()
assert (b.j_gold>0).all() and (b.j_first>b.pre_last).all() and (b.post_first>b.j_last).all()
b['phase_bin']=(b.pre_phase//10*10).astype(int)
b['wave_bin']=b.waves.clip(upper=5)
b['new']=b.fresh.gt(0)
b['short']=b.gap.le(60)
b['stack']=b.waves.gt(b.camps)
b['age']=b.pre_last//600
b['pre_span']=b.pre_last-b.pre_first;b['post_span']=b.post_last-b.post_first
b['mid']=(b.pre_last>=600)&(b.post_first<1200)
def agg(d,keys):
 t=d.groupby(keys,sort=False).agg(n=('cycle','size'),matches=('match','nunique'),pre=('pre','median'),waves=('waves','median'),neutral=('neutral_kills','median'),gold=('j_gold','median'),post=('post','median'),gap=('gap','median'),outbound=('to_j','median'),inside=('in_j','median'),back=('back','median'),mean_gold=('j_gold','mean'),mean_waves=('waves','mean'),mean_pre=('pre','mean'),mean_post=('post','mean'),fresh_pct=('new','mean'),gap60_pct=('short','mean'),total_gold=('j_gold','sum')).reset_index()
 return t
save(b,'clean')
g=agg(b,['group']);print(g.round(2).to_string(index=False))
for key,cols in [('groups',['group']),('by_hero',['hero','group']),('by_match',['match','group','hero']),('by_phase',['phase_bin']),('group_phase',['group','phase_bin']),('by_waves',['wave_bin']),('groups_waves',['group','wave_bin'])]:save(agg(b,cols),key)
save(agg(b[b.mid],['group']),'mid')
d=b[['group','hero','match','cycle','pre','pre_times','pre_gold','pre_phase','waves','camps','neutral_kills','j_times','j_gold','wave_ids','post','post_times','post_gold','to_j','in_j','back','gap','fresh']].copy()
d.columns='分组 英雄 比赛编号 片段编号 前段补刀数 前段逐刀时间 前段小兵击杀金币 离线前最后一刀秒位 野怪波数 营地数 野怪只数 逐只野怪击杀时间 野怪金币 营地坐标及刷新时间 后段补刀数 后段逐刀时间 后段小兵击杀金币 兵到野秒数 首野到末野秒数 野到兵秒数 两段兵线间隔秒数 间隔内新刷取用波数'.replace('离线前最后一刀秒位','前段末刀在分钟内的秒位').split()
save(d,'逐段记录')
print(agg(b,['wave_bin'])[['wave_bin','n','pre','waves','gold','post','gap']].round(1).to_string(index=False))
print(agg(b.assign(allrows=1),['allrows']).round(2).to_string(index=False))
print(b[b.mid].groupby('group')[['gap','pre','waves','j_gold','post']].median())
print(b[b.mid&b.waves.eq(2)&b.pre.eq(4)&b.post.eq(4)][['match','pre_times','j_times','post_times','j_gold','gap','wave_ids']].head(1).to_string(index=False))
