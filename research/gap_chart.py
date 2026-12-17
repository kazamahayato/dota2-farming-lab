from gapcheck import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
plt.rcParams['font.family']='Microsoft YaHei'
a=pd.read_csv(R/'bands.csv');b=pd.read_csv(R/'middle.csv')
fig=plt.figure(figsize=(12,7),facecolor='#f8f9f7')
ink='#133147';colors=['#008574','#bd5422']
def txt(x,y,t,n=12,c=ink,**kw):fig.text(x,y,t,fontsize=n,color=c,**kw)
txt(.05,.913,'打完第一波野，哪些位置更容易接上下一刀兵？',20,weight='bold')
for i,g in enumerate(pair):txt(.746+.108*i,.916,'● '+g,14,colors[i],weight='bold')
txt(.05,.855,'第一波野的末次击杀为起点，保留继续刷野的片段。按当时英雄到最近敌方小兵的直线距离分组。',12)
txt(.05,.761,'15 秒内在英雄附近补到兵的比例',14,weight='bold')
txt(.59,.761,'从 15 至 25 格出发',14,weight='bold')
ax=fig.add_axes([.09,.246,.44,.462],facecolor='#f8f9f7')
ax.axvspan(.51,1.49,color='#e1efeb')
ax.set(ylim=(0,1),xlim=(-.54,3.54),xticks=range(4),xticklabels=['0–15 格','15–25 格','25–35 格','超过 35 格'])
ax.yaxis.set_major_formatter(PercentFormatter(1));ax.tick_params(length=0,labelsize=11,colors=ink,pad=6)
for s in ax.spines.values():s.set_visible(False)
ax.set_axisbelow(True);ax.grid(axis='y',color='#d4dfe0',lw=.7)
for i,g in enumerate(pair):
 v=a[a.group==g].set_index('band').loc[['0-15','15-25','25-35','35+']]
 loc=np.arange(4)+.19*(2*i-1)
 ax.bar(loc,v.rate,width=.33,color=colors[i])
 for xx,(_,r) in zip(loc,v.iterrows()):
  ax.text(xx,r.rate+.018,f'{r.rate:.0%}',ha='center',va='bottom',color=colors[i],fontsize=12,weight='bold')
  ax.text(xx,.025,f'{int(r.ret)}/{int(r.n)}',ha='center',color='white',fontsize=9)
for j,g in enumerate(pair):txt(.81+.097*j,.672,g,12,colors[j],ha='center',weight='bold')
for j,(name,k,fmt) in enumerate([('前 4 秒与最近敌兵缩短','gain_any4','{:.1f} 格'),('15 秒内接近至 6 格','near15','{:.0%}'),('15 秒内在附近补兵','local15','{:.0%}'),('30 秒内先去其他营地补野','second30','{:.0%}'),('后 30 秒兵线金币','lane_gold','{:.0f}'),('后 30 秒野怪金币','j_gold','{:.0f}')]):
 y=.606-j*.069
 txt(.59,y,name,11)
 for i,g in enumerate(pair):txt(.81+i*.097,y,fmt.format(b[b.group==g][k].mean()),12,colors[i],ha='center',weight='bold')
txt(.05,.132,'图中分数为成功次数 / 片段数。右表使用均值或比例。附近补兵要求击杀时本体距小兵不超过 10 格，剔除可识别的代打。',10.5)
txt(.05,.081,'每组 9 场，三个英雄各 3 场。15 至 25 格是观察后选出的区间，放宽到 10 至 30 格时，两组补兵比例为 47% 和 36%。',10.5)
txt(.05,.032,'金币按玩家归属统计，包含幻象等收入。前 30 秒的兵野金币已存在组间差距，不能把差额当作这次选择带来的收益。',10.5)
fig.savefig(R/'distance.png',dpi=150)
plt.close(fig)
h=pd.read_csv(R/'contrast.csv')
h['excess']=(h.gap-30).clip(lower=0)
h['per_segment']=h.excess/h.groupby('group').gap.transform('size')
h['over30']=h.gap>30
h['long60']=h.gap>=60
write(h.groupby(['group','dead','pvp']).agg(n=('gap','size'),over30=('over30','sum'),long60=('long60','sum'),excess_per_segment=('per_segment','sum')).reset_index(),'tail')
assert h[h.alone].groupby('group').size().loc[pair].tolist()==[33,28]
assert a[a.band=='15-25'].set_index('group').loc[pair,'ret'].tolist()==[25,11]
