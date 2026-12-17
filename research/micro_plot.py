from micro_stats import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle
plt.rcParams['font.family']='Microsoft YaHei'
d=pd.read_csv(O/'pairs.csv').query('period==1 and hero_dist>=0').copy()
a=d[d.low>0].copy()
a['bx_rel']=a.bx-a.hx;a['by_rel']=a.by-a.hy
a['da_angle']=np.arctan2(a.y-a.hy,a.x-a.hx)
a['along']=np.cos(a.da_angle)*a.bx_rel+np.sin(a.da_angle)*a.by_rel
a['across']=-np.sin(a.da_angle)*a.bx_rel+np.cos(a.da_angle)*a.by_rel
assert np.max(abs(np.hypot(a.along,a.across)-a.db0))<1e-6
output(a,'coordinates')
navy='#183643';teal='#00867c';gray='#8c9daa'
fig=plt.figure(figsize=(16,7.9),facecolor='#f6f7f3')
def text(x,y,s,size=13,**kw):fig.text(x,y,s,fontsize=size,color=navy,**kw)
text(.033,.93,'第一刀前，另一只残血兵离一号位有多远？',23,weight='bold')
text(.034,.874,'每个点是一只候选小兵。将英雄移到原点，第一刀的目标方向统一向右，不缩放距离。虚线圈半径 2 格（256 游戏单位）。',14)
text(.034,.811,'第 10 至 20 分钟   /   667 次可观察机会',13,weight='bold')
fig.text(.55,.811,'●  1 秒内再次正补',color=teal,fontsize=14)
fig.text(.75,.811,'●  超过 1 秒',color='#657988',fontsize=14)
summary=[]
for i,g in enumerate(G):
 z=a[a.group==g];b=d[d.group==g];l=.034+i*.191
 ax=fig.add_axes([l,.344,.17,.35],facecolor='white')
 text(l,.728,g+'   '+str(len(z))+' 次',15,weight='bold')
 ax.axhline(0,color='#dae3e4');ax.axvline(0,color='#dae3e4')
 ax.add_patch(Circle((0,0),2,fill=False,edgecolor='#537684',ls='--',lw=1.1))
 ax.annotate('',(4.7,0),(0,0),arrowprops=dict(arrowstyle='->',color='#af6a25',lw=1.4))
 for flag,col in [(0,gray),(1,teal)]:
  v=z[z.quick==flag]
  ax.scatter(v.along,v.across,s=22,c=col,alpha=.78,edgecolor='white',linewidths=.3)
 ax.scatter([0],[0],marker='D',s=45,c=navy,edgecolors='white',zorder=5)
 ax.set(xlim=(-5,5),ylim=(-5,5),xticks=[-4,-2,0,2,4],yticks=[-4,-2,0,2,4],aspect='equal')
 ax.tick_params(length=0,labelsize=10,labelcolor='#526673')
 for sp in ax.spines.values():sp.set_color('#d4dfdf')
 n=(np.maximum(abs(z.along),abs(z.across))>5).sum()
 if n:ax.text(.04,.925,f'图外 {n} 点',fontsize=10,color='#617687',transform=ax.transAxes)
 for y,label,value in [(.257,'距第一目标',f'{z.da0.median():.2f} 格'),(.211,'距候选小兵',f'{z.db0.median():.2f} 格'),(.165,'候选在 2 格内',f'{(z.db0<=2).mean():.1%}'),(.119,'1 秒内再补',f'{z.quick.mean():.1%}')]:
  text(l,y,label,12);text(l+.17,y,value,13,weight='bold',ha='right')
 summary.append(dict(group=g,valid=len(b),opportunities=len(z),share=len(z)/len(b),next_in_1s=z.quick.sum(),quick=z.quick.mean(),first=z.da0.median(),second=z.db0.median(),two_cells=(z.db0<=2).mean(),pre1=z.db1.median(),pre2=z.db2.median(),offscreen=n))
text(.034,.044,'候选取第一刀死亡点 6 格内其余敌兵中生命比例最低、且不超过半血的一只。距离为中位数。再次正补可以是任意敌兵。',12)
output(pd.DataFrame(summary),'summary');fig.savefig(O/'positions.png',dpi=150);plt.close(fig)
fig,ax=plt.subplots(figsize=(8.2,4.4),facecolor='#f6f7f3');fig.subplots_adjust(left=.24,bottom=.22,right=.96,top=.76)
a['band']=pd.cut(a.db0,[-1,1.5,2,3,100],labels=['≤ 1.5','1.5 – 2','2 – 3','> 3'])
a['health']=np.where(a.blood0<=.25,'≤ 25%','25% – 50%')
b=a.groupby(['health','band'],observed=True).quick.agg(['size','sum','mean']).reset_index();output(b,'distance_hp')
labels=['≤ 25%','25% – 50%']
p=b.pivot(index='health',columns='band',values='mean').loc[labels]
ax.imshow(p,cmap=LinearSegmentedColormap.from_list('s',['#edf3f0','#83ccc3','#00665e']),vmin=.1,vmax=.8,aspect='auto')
ax.set_xticks(range(4),p.columns);ax.set_yticks([0,1],labels);ax.set_xlabel('英雄到候选小兵的距离（格）',fontsize=12);ax.set_ylabel('候选小兵剩余血量',fontsize=12)
for i,l in enumerate(labels):
 for j,c in enumerate(p.columns):
  r=b[(b.health==l)&(b.band==c)].iloc[0]
  ax.text(j,i,f"{r['mean']:.1%}\n{r['sum']} / {r['size']}",ha='center',va='center',fontsize=14,color='white' if r['mean']>.58 else navy)
fig.text(.055,.88,'第二刀在 1 秒内发生的比例',fontsize=19,color=navy,weight='bold')
fig.text(.055,.807,'第 10 至 20 分钟  ·  全部五组  ·  数字为一秒内再补次数 / 机会数',fontsize=11,color=navy)
for s in ax.spines.values():s.set_visible(False)
fig.savefig(O/'distance_hp.png',dpi=150)
