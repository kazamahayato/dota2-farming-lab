from laststep import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'font.sans-serif':['Microsoft YaHei'],'axes.unicode_minus':False,'font.size':10,'text.color':'#142f45','axes.labelcolor':'#587082','xtick.color':'#587082','ytick.color':'#587082'})
fig,(ax,bx)=plt.subplots(1,2,figsize=(12,5.75),gridspec_kw={'width_ratios':[1.12,1]})
fig.subplots_adjust(top=.72,bottom=.25,left=.068,right=.96,wspace=.24)
fig.text(.044,.908,'同一处下路兵线，同一座营地，凯在最后一刀后做了什么？',fontsize=18,weight='bold')
fig.text(.044,.836,'以最后一次正补为 0 秒，轨迹从提前 2 秒开始，到首次对野怪造成伤害为止。实心圆为正补时的英雄位置。',color='#486078',fontsize=11)
q=pd.read_csv(D/'demo.csv')
for a in [ax,bx]:
 for s in a.spines.values():s.set_visible(False)
 a.set_axisbelow(True);a.grid(color='#dde4e9');a.tick_params(length=0,pad=5)
ax.set_title('英雄实际轨迹   /   地图坐标',loc='left',weight='bold',pad=12)
ax.set(xlim=(156.8,177.6),ylim=(80.8,91.2),xticks=np.arange(158,177,3),yticks=np.arange(82,92,2));ax.set_aspect('equal',adjustable='box')
ax.scatter([158.5],[88.5],s=80,marker='s',color='#334a64')
ax.text(157.5,89.37,'营地 (158, 88)',fontsize=9)
bx.set_title('距营地中心的距离   /   格',loc='left',weight='bold',pad=12)
bx.set(xlim=(-2.5,13.9),ylim=(0,21),xticks=np.arange(-2,13,2),yticks=np.arange(0,21,5))
bx.axvline(0,color='#637083',ls='--',lw=1.3)
bx.set_xlabel('相对最后一次正补的时间（秒）')
for g,c in [('传奇','#c65828'),('冠绝','#008576')]:
 w=q[q.group==g];v=w[w.dt==0].iloc[0];f=w.iloc[-1]
 for sub,style in [(w[w.dt<=0],':'),(w[w.dt>=0],'-')]:
  ax.plot(sub.x,sub.y,color=c,lw=2,ls=style);bx.plot(sub.dt,sub.dist,color=c,lw=2.25,ls=style)
 ax.scatter(v.x,v.y,color=c,s=48,zorder=5);ax.scatter(f.x,f.y,s=55,fc='white',ec=c,lw=1.8,zorder=6)
 bx.scatter([0,f['dt']],[v.dist,f.dist],color=c,s=36,zorder=3)
 bx.text(f['dt']-.8,f.dist-1.6,format(f['dt'],'.2f')+' 秒',fontsize=9,color=c,weight='bold')
ax.text(169,82.1,'传奇   10:35.83',color='#c65828',weight='bold')
ax.text(164.6,89.6,'冠绝   17:38.87',color='#008576',weight='bold')
bx.scatter(6.2333,16.27,s=45,marker='D',color='#c65828',zorder=4)
bx.text(2.5,18.08,'传奇在 +6.23 秒反补旗兵',color='#c65828',weight='bold',fontsize=9)
bx.text(1.8,6,'冠绝',color='#008576',weight='bold')
fig.text(.044,.096,'传奇这段还对攻城车造成伤害并反补旗兵。从反补到首次打野用时 5.87 秒。冠绝这段补完后附近已无敌兵。',fontsize=10.5)
fig.text(.044,.039,'录像 9143742659 与 9143666658   /   片段处于不同分钟，兵种、装备和周围局势也有差异，仅用于解释计时。',color='#526d81',fontsize=9.5)
fig.savefig(D/'凯的转野轨迹.png',dpi=135)

