from spread import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.cm import ScalarMappable
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False})
edges=np.arange(56,201,16)
a=np.load(out/'seconds.npy')
bins=[];stats=[];bygame=[]
def hist(q,w=None):
 return np.histogram2d(q[:,5],q[:,4],bins=[edges,edges],weights=w)[0]
def calc(q):
 return round(q[:,6:].sum()*60/len(q),1) if len(q) else ''
def draw(label,start,end,name):
 fig=plt.figure(figsize=(18,10),facecolor='#f4f5f2')
 def txt(x,y,s,size=13,color='#172f36',**kw):fig.text(x,y,s,fontsize=size,color=color,**kw)
 txt(.032,.934,'四名队友分散时，一号位在哪里发育？',26,weight='bold')
 txt(.97,.938,label+'   /   每组 9 场',16,ha='right')
 txt(.033,.885,'四名队友两两相距至少 16 格，五人均有位置记录。统一己方基地在左下、敌方在右上，虚线框为优势路外塔及附近野区。',14)
 maps=[LinearSegmentedColormap.from_list('time',['#172e39','#236578','#33b5a8','#b3e691','#ffed8c']),LinearSegmentedColormap.from_list('gold',['#292a46','#80518a','#ce6873','#faab55','#ffed8c'])]
 for row,(y,title,top,ticks,lab) in enumerate([(.80,'停留时间占比',10,[0,2,4,6,8,10],'每格占本组分散时间的百分比'),(.394,'兵线与野怪收入',1000,[0,200,400,600,800,1000],'每格金币 / 分钟，灰色表示停留不足 30 秒或不足 3 场')]):
  txt(.032,y,title,17,weight='bold');txt(.175,y,lab,12)
  bar=fig.colorbar(ScalarMappable(norm=Normalize(0,top),cmap=maps[row]),cax=fig.add_axes([.65,y+.004,.31,.014]),orientation='horizontal',ticks=ticks)
  bar.set_ticklabels([str(v)+('%' if row==0 else '')+('+' if v==top else '') for v in ticks])
  bar.outline.set_visible(False);bar.ax.tick_params(length=0,labelsize=10)
 for col,g in enumerate(groups):
  js=[j for j,r in enumerate(games) if r['group']==g]
  z=a[np.isin(a[:,0],js)&(a[:,1]>=start)&(a[:,1]<end)&(a[:,2]==1)]
  q=z[z[:,3]>=16];sec=hist(q);gold=hist(q,q[:,6:].sum(1));assert sec.sum()==len(q)
  count=sum(hist(q[q[:,0]==j])>0 for j in js)
  share=100*sec/len(q);rate=60*gold/np.maximum(sec,1)
  keep=(sec>=30)&(count>=3)
  for j in js:
   u=q[q[:,0]==j];bygame.append([name,g,games[j]['hero'],games[j]['match'],len(u),calc(u)])
  for y,x in np.ndindex(sec.shape):
   bins.append([name,g,edges[x],edges[y],int(sec[y,x]),int(count[y,x]),round(share[y,x],3),int(gold[y,x]),round(rate[y,x],1) if keep[y,x] else ''])
  for t in [12,16,20]:
   v=z[z[:,3]>=t];stats.append([name,g,t,len(v),len(set(v[:,0])),calc(v),round(100*(v[:,5]<104).mean(),1),round(100*(v[:,1]<600).mean(),1)])
  left=.032+.19*col
  txt(left,.747,g,16,weight='bold');txt(left+.017+.155,.747,f'{len(q)//60} 分 {len(q)%60:02d} 秒',12,ha='right')
  txt(left,.342,g,16,weight='bold');txt(left+.172,.342,f'{calc(q):.0f} 金 / 分',13,ha='right',weight='bold')
  for r,yy in enumerate([.424,.019]):
   ax=fig.add_axes([left,yy,.172,.3096]);ax.set_facecolor('#cbd1d2')
   ax.imshow(share if not r else np.ma.masked_where(~keep,rate),origin='lower',extent=(56,200,56,200),cmap=maps[r],vmin=0,vmax=[10,1000][r],interpolation='nearest')
   for i in edges:
    ax.axhline(i,color='white',alpha=.13,lw=.6);ax.axvline(i,color='white',alpha=.13,lw=.6)
   for xs,ys in [([86,78,78,86,174],[86,105,151,174,174]),([86,106,154,176,176],[86,78,78,100,174]),([86,174],[86,174])]:
    ax.plot(xs,ys,color='white',alpha=.48,lw=1.3)
   ax.add_patch(plt.Rectangle((152,56.5),47.5,47.5,fill=False,edgecolor="white",linestyle=(0,(4,3)),lw=1.5))
   ax.scatter([86,174],[86,174],s=48,marker='s',c=['#2ac5bc','#e75b53'],edgecolors='white',linewidths=1)
   ax.set_xticks([]);ax.set_yticks([])
   for spine in ax.spines.values():spine.set_visible(False)
 fig.savefig(out/(name+'.png'),dpi=145);plt.close(fig)
draw('全场',0,99999,'full')
draw('第 10 至 30 分钟',600,1800,'mid')
for n,header,data in [('summary','period group min_distance seconds games farm_gpm bottom_y_under104_pct pre10_pct',stats),('grid','period group x_min y_min seconds games share_pct gold shown_gpm',bins),('matches','period group hero match seconds farm_gpm',bygame)]:
 with (out/(n+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(data)
