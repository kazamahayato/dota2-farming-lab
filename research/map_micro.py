from micro_events import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family']='Microsoft YaHei'
v=pd.read_csv(O/'coordinates.csv').merge(M[['match','slot']],on='match')
fig,axs=plt.subplots(1,5,figsize=(16,4.65),facecolor='#f6f7f3')
fig.subplots_adjust(left=.025,right=.975,top=.69,bottom=.06,wspace=.07)
for ax,g in zip(axs,G):
 a=v[v.group==g]
 ax.set_title(g,fontsize=14)
 ax.plot([86,78,78,86,174,176,176,154,106,86,174],[86,105,151,174,174,100,78,78,78,86,174],color='#dce4df',lw=2,zorder=0)
 ax.plot([56,200],[200,56],color='#dce4df',ls='--',lw=1,zorder=0)
 for flag,c in [(0,'#8c9daa'),(1,'#00867c')]:
  w=a[a.quick==flag];x=np.where(w.slot<5,w.x,256-w.x);y=np.where(w.slot<5,w.y,256-w.y)
  ax.scatter(x,y,s=18,c=c,alpha=.72,lw=.3,edgecolors='white')
 ax.set(xticks=[],yticks=[],xlim=(56,200),ylim=(56,200),aspect='equal')
 for s in ax.spines.values():s.set_color('#c8d7d9')
fig.text(.025,.883,'附近有另一只残血兵时，第一刀发生在哪里？',size=20,weight='bold',color='#193347')
fig.text(.025,.773,'小兵死亡点  ·  同时多杀取中心  ·  己方基地统一在左下  ·  每点一次机会，密集处有重叠',size=13,color='#193347')
fig.text(.68,.773,'●  1 秒内再补',color='#00867c',size=13);fig.text(.83,.773,'●  超过 1 秒',color='#687f8e',size=13)
fig.savefig(O/'map.png',dpi=145)
expected=pd.read_csv(P/'discovery/kill_timing.csv')
b=pd.read_csv(O/'pairs.csv');q=b.groupby(['match','period']).quick.agg(['mean','size']).reset_index()
ref=q.merge(expected.assign(period=expected.start//600),on=['match','period'])
assert len(ref)==90 and np.allclose(ref['mean'],ref.p1,atol=.000001) and (ref['size']==ref.intervals).all()
assert len(v)==667 and len(set(v.match))==45
print('verified')

