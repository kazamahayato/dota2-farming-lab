from long_compare import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':10,'axes.unicode_minus':False,'text.color':'#142f42','xtick.color':'#536b7a','ytick.color':'#536b7a'})
fig=plt.figure(figsize=(12,8.6),facecolor='#f5f7fa')
fig.text(.06,.94,'连续三分钟  /  夜魇敌法师',size=20,weight='bold')
fig.text(.06,.895,'两场均从整分钟刷新后第 1 秒起算。收入只计兵线与野怪，时间轴按各自起点对齐。',size=11)
def style(ax):
 ax.set_axisbelow(True);ax.grid(color='#e3ebef')
 for s in ax.spines.values():s.set_visible(False)
ax=fig.add_axes([.09,.585,.82,.26]);style(ax)
for (m,t),c in zip(cases,['#007c77','#ad4b13']):
 a=data(m,True);e=a['E']
 money=e.lane+e.neutral
 sel=e.t.between(t,t+180)
 xx=e.t[sel]-t;yy=money[sel]-money[e.t<=t].iloc[-1]
 ax.step(xx,yy,where='post',c=c,lw=2,label=rank(m)+'  '+str(t//60)+':01 开始')
 for j in [60,120,180]:
  y=yy[xx<=j].iloc[-1]
  ax.scatter(j,y,color=c,s=22)
  ax.text(j+1,y+(55 if (j==180)==(m==cases[0][0]) else -120),str(y),color=c,weight='bold')
ax.legend(loc='upper left',frameon=False);ax.set_xlim(0,192);ax.set_ylim(0,2500);ax.set_xticks(range(0,181,30));ax.set_xlabel('已过秒数')
fig.text(.06,.47,'传奇 30:01  /  同一个目标，两种走法',size=15,weight='bold')
a=fig.add_axes([.055,.082,.45,.345]);style(a)
m=cases[1][0];q,v,r=process(m,1681)
q=q[q.t.between(1800.8,1814.56)]
for _,g in q.groupby((q.move=='blink').cumsum()):a.plot(g.x,g.y,c='#ad4b13',lw=2.8)
for j in np.flatnonzero((q.move=='blink').values):a.plot(q.x.iloc[j-1:j+1],q.y.iloc[j-1:j+1],c='#ad4b13',ls='--',lw=2)
f=st(m)(1801.05)
for i in ['B','D']:
 g=f[f.camp==i]
 a.scatter(g.x,g.y,c='#007c77',s=30)
 a.text(g.x.mean()+110,g.y.mean()-40,i+' 营',weight='bold')
a.annotate('',xy=(-4776,3952),xytext=(-6117,4153),arrowprops=dict(arrowstyle='->',color='#007c77',lw=2,linestyle='dashed'))
a.scatter([-6117],[4153],color='#ad4b13');a.text(-6460,4380,'清线结束')
a.text(-5590,1550,'30:04.93 闪烁',color='#ad4b13')
a.set_aspect('equal');a.set_xlim(-6750,-3010);a.set_ylim(1250,5250)
for j,(title,s) in enumerate([('30:01   上路兵线清完','B 营有 3 只巨魔，D 营有 3 只鹰身女妖。\nAI 计划先闪向 B，再去 D、E、F。'),('30:05   玩家向南闪烁','橙色实线为步行，橙色虚线为闪烁。\n绿色箭头仅标目标方向，未模拟地形。'),('30:14.53   首次攻击 B 营','转场约 13.7 秒，步行约 4,972 码。\n随后玩家在 D 营附近击杀了剩余巨魔。')]):
 fig.text(.49,.39-j*.119,title,size=12,weight='bold')
 fig.text(.49,.324-j*.119,s,size=10.5,linespacing=1.6)
fig.savefig(out/'long_routes.png',dpi=118)

