from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
O=Path('pilot/links')
games=json.loads((O/'data.json').read_text(encoding='utf8'))
plt.rcParams['font.family']='Microsoft YaHei'
groups=['职业','冠绝','超凡','万古','传奇']
heroes=['敌法师','凯','齐天大圣']
def plot(hero):
 fig,ax=plt.subplots(3,5,figsize=(15,10.65),facecolor='#f5f5ef')
 fig.subplots_adjust(left=.024,right=.976,bottom=.06,top=.866,wspace=.06,hspace=.16)
 fig.text(.024,.947,hero+'   /   一号位收入连线',size=22,color='#142c39',weight='bold')
 fig.text(.975,.946,'10:00 – 20:00     ·     每格一场，己方基地在左下',size=14,color='#142c39',ha='right')
 fig.text(.024,.906,'蓝点为兵线，橙点为野怪。点越大，该笔收入越高。按时间顺序直连，间隔越久线越深。',size=13,color='#344e64')
 for col,g in enumerate(groups):
  for row,(_,_,k,d,pts) in enumerate(v for v in games if v[:2]==[hero,g]):
   a=ax[row,col];a.set_facecolor('#fdfdfa');a.set(xlim=(52,204),ylim=(52,204),xticks=[],yticks=[]);a.set_aspect('equal')
   for sp in a.spines.values():sp.set_color('#cedad9')
   if row==0:a.set_title(g,fontsize=15,pad=6)
   a.plot([86,78,78,86,174,176,176,154,106,86,174],[86,105,151,174,174,100,78,78,78,86,174],lw=1.6,color='#e5e9df',zorder=0)
   a.plot([56,200],[200,56],lw=1,ls='--',color='#e1e9ea',zorder=0)
   p=[r for r in pts if 600<=r[0]<1200]
   lines=[];cols=[]
   for u,v in zip(p,p[1:]):
    if None in u[1:3]+v[1:3]:continue
    lines.append([u[1:3],v[1:3]]);cols.append((.09,.18,.28,.18+.63*min(1,(v[0]-u[0])/25)))
   a.add_collection(LineCollection(lines,colors=cols,linewidths=.92,zorder=1))
   a.scatter([r[1] for r in p],[r[2] for r in p],s=[3+.16*r[4] for r in p],c=[{13:'#0077aa',14:'#ec771b',0:'#a04491'}[r[3]] for r in p],alpha=.74,zorder=2,edgecolors='none')
   a.text(.035,.92,str(len(p))+' 笔',transform=a.transAxes,color='#102e40',size=11,weight='bold')
   a.text(.98,.025,str(k),transform=a.transAxes,color='#637b86',size=8,ha='right')
 fig.text(.024,.018,'同一时刻到账合并为一个点，混合来源用紫色。连线代表相邻收入时英雄位置的位移，不代表实际行走路径。',size=12,color='#344e64')
 fig.savefig(O/(hero+'.png'),dpi=130);plt.close(fig)
for h in heroes:plot(h)
