from explore import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family']='Microsoft YaHei'
v=pd.read_csv(O/'kill_timing.csv')
fig,axs=plt.subplots(1,2,figsize=(11,4.65),sharey=True,facecolor='#f6f6f2')
fig.subplots_adjust(left=.074,right=.976,top=.74,bottom=.18,wspace=.1)
fig.text(.04,.904,'连续两次正补，相隔不超过 1 秒的比例',size=19,weight='bold',color='#193347')
fig.text(.04,.826,'每个点代表一场比赛，横线为该组 9 场的中位数。相同时间的多次击杀合并为一次。',size=11,color='#3a5664')
for ax,(j,a) in zip(axs,v.groupby('start')):
 ax.set_facecolor('#f6f6f2')
 ax.set_title('前 10 分钟' if not j else '第 10 至 20 分钟',fontsize=13,loc='left',pad=7)
 for i,g in enumerate(G):
  b=a[a.group==g];y=b.p1*100
  assert len(y)==9
  for z,(h,d) in enumerate(b.groupby('hero')):
   ax.scatter(i+(z-1)*.19+np.array([-.045,0,.045]),d.p1*100,c=['#047d84','#ca7029','#6665aa'][z],s=25,label=h if not i else None,alpha=.75,edgecolors='white',linewidths=.4)
  ax.plot([i-.32,i+.32],[y.median()]*2,color='#0f2533',lw=2.4)
  ax.text(i,49,f'{y.median():.1f}%',ha='center',color='#0f2533',fontsize=11,weight='bold')
 ax.set_xticks(range(5),G);ax.set_ylim(-2,53);ax.set_yticks(range(0,50,10),[str(x)+'%' for x in range(0,50,10)])
 ax.grid(axis='y',color='#d5dbda',lw=.7);ax.set_axisbelow(True);ax.tick_params(length=0,pad=6)
 for sp in ax.spines.values():sp.set_visible(False)
print(v.p1.max())
axs[0].legend(loc='upper left',bbox_to_anchor=(-.04,-.12),ncol=3,frameon=False)
fig.savefig(O/'timing.png',dpi=155)
