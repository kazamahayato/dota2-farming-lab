from gapcheck import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family']='Microsoft YaHei'
fig=plt.figure(figsize=(12,7.8),facecolor='#f7f8f6')
navy='#152f43';colors=['#008575','#c7672b']
def text(x,y,t,n=12,c=navy,**kw):fig.text(x,y,t,fontsize=n,color=c,**kw)
text(.045,.928,'一波野怪夹在两次补兵之间，间隔差在哪里？',20,weight='bold')
text(.046,.87,'每个点是一段记录。横轴为秒，数字为中位数。分行筛选，后两行是第三行的两个子集。',12)
for j,g in enumerate(pair):text(.74+.11*j,.928,'● '+g,13,colors[j],weight='bold')
ax=fig.add_axes([.235,.145,.719,.66]);ax.set_facecolor('#f7f8f6')
rng=np.random.default_rng(432)
for i,(label,y) in enumerate([('全部片段',p),('去掉两场高频样本',p[~p.match.isin([9143741984,9143779297])]),('本人在附近且存活',p[p.clear]),('其中无英雄伤害接触',p[p.alone]),('其中有英雄伤害接触',p[p.clear&~p.alone])]):
 for j,g in enumerate(pair):
  a=y[y.group==g].gap;v=4-i+.154*(1-2*j);m=a.median()
  ax.scatter(a,v+rng.uniform(-.087,.087,len(a)),s=15,c=colors[j],alpha=.45,lw=0)
  ax.plot([m,m],[v-.128,v+.128],color=colors[j],lw=3)
  ax.text(105,v,f'{m:.1f} 秒   {len(a)} 段',color=colors[j],fontsize=11,va='center',weight='bold')
 ax.text(-3,4-i,label,ha='right',va='center',fontsize=12,color=navy)
 ax.axhline(3.5-i,color='#d9e0df',lw=.8)
ax.set(ylim=(-.51,4.48),xlim=(0,104),yticks=[],xticks=np.arange(0,101,10));ax.set_position([.225,.145,.603,.66]);ax.tick_params(length=0,labelsize=11);ax.grid(axis='x',alpha=.25);ax.set_axisbelow(True)
for spine in ax.spines.values():spine.set_visible(False)
text(.046,.065,'只显示 0 至 104 秒，统计保留所有长间隔。本人在附近要求四个关键击杀时点距目标均不超过 10 格，且无幻象代打记录。',11)
text(.046,.027,'伤害接触按整个间隔判断，时间越长越容易被计入。各行差距不能相加解释。',11)
fig.savefig(R/'contrast.png',dpi=160)
plt.close(fig)
x=pd.read_csv(R/'contrast.csv')
y=x.groupby(['group','hero','match']).agg(n=('gap','size'),sec=('gap','median'),fast=('short10','sum'),ill=('illusion','sum'),suspect=('suspect','sum'),local=('clear','sum'),no_contact=('alone','sum')).reset_index()
write(y,'per_game')
print(x.query('gap<1')[['cycle','pre_last','j_first','j_last','post_first','d0','d1','d2','d3','ill_pre','ill_post']].to_string(index=False))
print(x[x.clear].groupby(['group','pvp'])[['damage_seconds','after_contact','span','out_wait','back_wait','arrival' if 'arrival' in x else 'gap']].median())
print(x[x.clear].groupby(['group','pvp']).return_same.agg(['size','sum']))
print(x[x.alone].groupby(['group','hero']).gap.median())
