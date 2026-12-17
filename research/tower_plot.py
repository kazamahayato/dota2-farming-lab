from tower import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams['font.family']='Microsoft YaHei'
allrows=list(rows(folder/'kills.csv'))
assert len({r['match'] for r in allrows})==45
labels=['己方塔后','己方侧','塔间中段','敌方侧','敌方塔后']
windows=[('分散时 · 全场固定塔位',lambda r:r['spread']=='1'),('分散时 · 双方一塔均在',lambda r:r['spread']==r['own_live']==r['opp_live']=='1'),('全部正补 · 全场固定塔位',lambda r:True),('全部正补 · 双方一塔均在',lambda r:r['own_live']==r['opp_live']=='1'),('分散时 · 至少一塔已掉',lambda r:r['spread']=='1' and min(r['own_live'],r['opp_live'])=='0'),('分散时 · 10至30分钟',lambda r:r['spread']=='1' and 600<=float(r['t'])<1800)]
cmap=LinearSegmentedColormap.from_list('density',['#f0f3f1','#c9ebe2','#72c9ba','#12877f','#064841'])
data=[]
for title,cond in windows:
 for g in groups:
  selected=[r for r in allrows if r['group']==g and cond(r)]
  cnt=np.bincount([int(r['zone']) for r in selected],minlength=5)
  n=len(selected)
  data.append([title,g,len(set(r['match'] for r in selected)),n,*cnt,*np.round(100*cnt/n,1),round(100*sum(float(r['own_dist'])<float(r['opp_dist']) for r in selected)/n,1),sum(r['role_lane']=='safe' for r in selected)])
with (folder/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['范围','组别','有记录场次','正补数',*labels,*[l+'%' for l in labels],'更近己方塔%','优势路正补数']);w.writerows(data)
for start,name in [(0,'spread'),(2,'all')]:
 fig=plt.figure(figsize=(11,8.4),facecolor='white')
 def text(x,y,s,size=12,**kw):fig.text(x,y,s,fontsize=size,color='#16383c',**kw)
 text(.05,.936,'一号位补刀时，小兵相对双方一塔的位置',21,weight='bold')
 text(.05,.891,('四名队友两两距离至少 16 格，五人均有位置记录' if start==0 else '不限制队友距离')+'   /   每行按该组正补次数计算占比',12)
 for z in range(2):
  panel=data[(start+z)*5:(start+z+1)*5];y=.542-.402*z
  text(.05,y+.286,('A   全场，塔被拆后仍以原址定位' if not z else 'B   仅保留该路双方一塔都在的时段'),15,weight='bold')
  ax=fig.add_axes([.142,y,.704,.221]);arr=np.array([r[9:14] for r in panel])
  ax.imshow(arr,cmap=cmap,vmin=0,vmax=60,aspect='auto')
  for j,row in enumerate(arr):
   for x,v in enumerate(row):ax.text(x,j,f'{v:.1f}%',ha='center',va='center',fontsize=13,color='white' if v>=40 else '#102f31')
   ax.text(4.71,j,f'{panel[j][3]} 刀',va='center',fontsize=12,color='#345960')
  ax.set_xticks(range(5),labels);ax.set_yticks(range(5),groups)
  ax.xaxis.tick_top();ax.tick_params(length=0,pad=8,labelsize=12)
  for sp in ax.spines.values():sp.set_visible(False)
  for i in range(4):
   ax.axvline(i+.5,color='white',lw=2);ax.axhline(i+.5,color='white',lw=2)
 text(.05,.072,'将小兵死亡点投影到该路双方一塔的连线上，两塔之间等分三段。塔后指越过塔位，不代表进入攻击范围。',11)
 text(.05,.031,'每组 9 场候选比赛。仅计成功定位的敌方小兵击杀，颜色越深占比越高。',11)
 fig.savefig(folder/(name+'.png'),dpi=155);plt.close(fig)
