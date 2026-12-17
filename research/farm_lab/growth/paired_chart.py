import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
out=Path(__file__).resolve().parent/'oracle'
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.unicode_minus':False,'text.color':'#142f42','xtick.color':'#536b7a','ytick.color':'#536b7a'})
q,c,b=[pd.read_csv(out/f'paired_{f}.csv') for f in ('points','camps','blinks')]
fig=plt.figure(figsize=(12,8),facecolor='#f6f8fa')
fig.text(.06,.935,'敌法师  /  同一条四营路线',fontsize=21,weight='bold')
fig.text(.06,.885,'实际轨迹按游戏世界坐标等比例绘制。实线为步行，虚线为闪烁，圆点为每营首次命中时的位置。',color='#40586a')
for j,(r,col) in enumerate([('冠绝','#007c77'),('传奇','#b8561d')]):
 a=fig.add_axes([.065+.49*j,.435,.405,.335])
 g=c[c['rank']==r];lo=g.start.min();hi=g.end.max()
 p=q[(q['rank']==r)&q.t.between(lo,hi)]
 for _,s in p.groupby(p.cast.cumsum()):a.plot(s.x,s.y,color=col,lw=2.3)
 for z in b[(b['rank']==r)&b.t.between(lo,hi)].itertuples():
  a.plot([z.from_x,z.to_x],[z.from_y,z.to_y],ls='--',lw=1.65,color=col)
 for z in g.itertuples():
  pt=p.iloc[(p.t-z.start).abs().argmin()]
  a.scatter(pt.x,pt.y,c=col,s=45,zorder=4)
  a.annotate(dict(H='H  起点',I='I  泥人',F='F  蛙群',E='E  末营')[z.camp],(pt.x,pt.y),xytext=(-46 if z.camp in 'HI' else -23,24 if z.camp=='I' else 14 if z.camp!='E' else -25),textcoords='offset points',weight='bold')
 a.set(xlim=(-3250,2050),ylim=(2050,5450),aspect='equal')
 a.set_title(f'{r}   {int(lo//60):02}:{lo%60:05.2f}   ·   {int(g.attacks.sum())} 次普攻   ·   {int(g.jumps.sum())} 次闪烁',loc='left',color=col,pad=12,fontsize=13)
 a.grid(color='#e3ebef');a.set_axisbelow(True)
 for s in a.spines.values():s.set_visible(False)
fig.text(.06,.35,'从 H 最后一击开始，到 F 最后一击结束',fontsize=15,weight='bold')
fig.text(.06,.303,'两人都击杀 9 只野怪，收入均为 203 金。浅色表示转场，深色表示从首次伤害到最后一次伤害。',color='#40586a')
ax=fig.add_axes([.115,.117,.825,.15],facecolor='none')
for j,(r,col) in enumerate([('冠绝','#007c77'),('传奇','#b8561d')]):
 g=c[(c['rank']==r)&c.camp.isin(['I','F'])]
 pos=0
 for z in g.itertuples():
  for w,name in [(z.transfer,'转场'),(z.clear,z.camp)]:
   light=name=='转场'
   ax.barh(1-j,w,left=pos,height=.74,color=col,alpha=.16 if light else 1)
   ax.text(pos+w/2,1-j,f'{name}  {w:.2f}',ha='center',va='center',color='#142f42' if light else 'white')
   pos+=w
 ax.text(pos+.18,1-j,f'{pos:.2f} 秒',color=col,va='center',weight='bold')
ax.set_yticks([0,1],['传奇','冠绝']);ax.set_xlim(0,17.5);ax.set_xticks([]);ax.tick_params(length=0,pad=10)
for s in ax.spines.values():s.set_visible(False)
fig.text(.06,.043,'录像  9146788038  /  9145888364      ·      H 和 E 的野怪组合不同，耗时对比仅取中间两营。',color='#536b7a',fontsize=10)
fig.savefig(out/'paired_routes.png',dpi=125)
