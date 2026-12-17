from rescan_stats import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from matplotlib.collections import LineCollection
mpl.rcParams.update({'font.sans-serif':['Microsoft YaHei'],'axes.unicode_minus':False,'font.size':10,'text.color':'#142f45','axes.labelcolor':'#587082','xtick.color':'#587082','ytick.color':'#587082'})
q=pd.read_csv(O/'verification_game.csv').join(a.groupby('match').side.first(),on='match')
vals=[]
for j in ['LJ_gap','LJ_direct','before','JL_gap','verified15']:
 for f in ['hero+side','hero+side+volume+nw','hero*side']:
  fit=smf.ols(j+'~code+'+f,q[q.code<4]).fit(cov_type='HC3',use_t=True)
  vals.append(dict(field=j,control=f,coef=fit.params['code'],p=fit.pvalues['code']))
save(pd.DataFrame(vals),'side')
colors=['#b85827','#a97527','#3276a5','#008474','#737086']
def clean(ax):
 for s in ax.spines.values():s.set_visible(False)
 ax.tick_params(length=0,pad=6)
fig,axs=plt.subplots(1,3,figsize=(12,5.15))
fig.subplots_adjust(left=.067,right=.98,top=.72,bottom=.185,wspace=.23)
fig.text(.035,.9,'补完兵以后，多久能接上第一只野怪？',fontsize=19,weight='bold')
fig.text(.035,.835,'10–20 分钟    /    45 场一号位录像    /    每个圆点代表一场比赛的中位数，竖线和数字为组内中位数',fontsize=10.5,color='#4e6274')
for ax,(col,title,lim,tt) in zip(axs,[('LJ_gap','两次击杀间隔（秒）',(0,26),np.arange(0,26,5)),('LJ_direct','击杀点直线距离（格）',(0,46),np.arange(0,46,10)),('before','补兵前 2 秒接近营地的距离（格）',(-4,4),np.arange(-4,5,2))]):
 clean(ax);ax.set_xlim(*lim);ax.set_ylim(-.65,4.75)
 ax.set_xticks(tt);ax.set_yticks(range(5),order[::-1] if col=='LJ_gap' else ['']*5)
 ax.set_title(title,loc='left',fontsize=11,pad=10,weight='bold')
 ax.grid(axis='x',color='#e0e9ef');ax.axhspan(-.59,.54,color='#f5f6f9',zorder=-1)
 if col=='before':ax.axvline(0,color='#8fa7b6',lw=1.2)
 for i,g in enumerate(order):
  v=q[q.group==g][col].sort_values().values;med=np.median(v);y=4-i;c=colors[i]
  ax.scatter(v,y+np.array([0,.11,-.1,.17,-.15,.06,-.02,.12,-.1]),color=c,s=26,alpha=.65,lw=0,zorder=3)
  ax.vlines(med,y-.22,y+.22,color=c,lw=3,zorder=4)
  ax.text(med,y+.28,format(med,'+.2f' if col=='before' else '.1f'),ha='center',color=c,weight='bold')
fig.text(.035,.045,'右图以随后击杀的野怪所属营地为参照。正值表示接近，负值表示远离。职业组单独参考。',color='#476277')
fig.savefig(O/'分段对比.png',dpi=145)
y=pd.read_csv(O/'approach.csv').join(a.groupby('match').side.first(),on='match')
fig,axs=plt.subplots(2,2,figsize=(10,10))
fig.subplots_adjust(left=.07,right=.965,top=.857,bottom=.088,wspace=.09,hspace=.22)
fig.text(.066,.945,'从最后一个兵，到第一只野怪',fontsize=20,weight='bold')
fig.text(.066,.903,'橙点为小兵击杀坐标，蓝点为野怪击杀坐标，空心方块为营地。连线仅表示直线距离。',color='#476277',fontsize=11)
for i,g in enumerate(['传奇','冠绝']):
 for j,side in enumerate([0,1]):
  ax=axs[j,i];clean(ax);ax.set_aspect('equal')
  w=y[(y.group==g)&(y.side==side)]
  ax.set_title(g+'   /   '+['天辉','夜魇'][side]+'     '+str(w.match.nunique())+' 场 · '+str(len(w))+' 段',loc='left',fontsize=12,weight='bold')
  ax.set_facecolor('#f5f8fa');ax.set_axisbelow(True);ax.grid(color='white',lw=1)
  ax.set_xlim(48,208);ax.set_ylim(48,208);ax.set_xticks(np.arange(60,201,20));ax.set_yticks(np.arange(60,201,20))
  ax.scatter(*(camps+.5).T,marker='s',s=32,lw=1,fc='none',ec='#8c9fa9')
  ax.add_collection(LineCollection(w[['x','y','nx','ny']].values.reshape(-1,2,2),colors='#385675',lw=1,alpha=.53))
  for x0,y0,c in [('x','y','#dc6627'),('nx','ny','#007b9c')]:ax.scatter(w[x0],w[y0],color=c,s=22,lw=.4,edgecolors='white',zorder=3)
  assert w[['x','y','nx','ny']].min().min()>=48 and w[['x','y','nx','ny']].max().max()<=208
fig.text(.065,.022,'四图使用同一地图坐标系。各阵营的英雄构成和场次不均，点位密度只作描述。',color='#476277')
fig.savefig(O/'兵野坐标.png',dpi=150)

