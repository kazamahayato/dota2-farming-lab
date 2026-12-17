import pandas as pd,numpy as np,json
from pathlib import Path
b=Path(__file__).resolve().parent
out=b.parents[1]/'local/bench20'
meta=pd.read_csv(b.parent/'route_bc/splits.csv',dtype={'match':str})
ai=json.loads((b/'session01.json').read_text(encoding='utf-8-sig'))['teams']['3']
ref=(ai['earned']+ai['passive'])/10
rows=[];dropped=[]
for m in meta[meta['rank']=='冠绝'].match:
 path=out/(m+'.txt')
 if not path.exists():continue
 lines=path.read_text().splitlines()
 def read(k):return np.array([l.split()[1:] for l in lines if l.startswith(k+' ')],float)
 h=read('H');e=read('E');v=read('V').ravel()
 if not len(h) or not len(e) or h[-1,0]<1200 or e[-1,1]<1199 or h[0,0]>600:
  dropped.append(m);continue
 e=e[np.argsort(e[:,1],kind='stable')]
 def econ(t):return e[np.searchsorted(e[:,1],t+.001,side='right')-1]
 start=econ(600);bf=h[h[:,5]==1,0];bt=bf[0] if len(bf) else np.nan
 for dur in (600,120,60,30):
  for t in range(600,1200,dur):
   a=h[(h[:,0]>=t-.001)&(h[:,0]<t+dur-.001)]
   if not len(a):continue
   num=((v>=t-.001)&(v<t+dur-.001)).sum()
   alive=a[:,1].min()>0 and np.diff(np.r_[t,a[:,0],t+dur]).max()<.55
   foe=a[:,2].min();ally=a[:,3].min()
   clean=alive and num==0 and a[:,4].min()==9
   r=(econ(t+dur)-econ(t))*60/dur
   rows.append(dict(match=m,t=t,dur=dur,nw10=start[5],level10=h[np.argmin(abs(h[:,0]-600)),6],bf=bt,share=a[:,5].mean(),pvp=num,foe=foe,ally=ally,tracked=a[:,4].min(),alive=alive,clean=clean,quiet=clean and foe>=1500,solo=clean and min(foe,ally)>=1500,gpm=r[7],passive=r[8],lane=r[10],neutral=r[11],farm=r[8]+r[10]+r[11],lh=r[12]))
a=pd.DataFrame(rows)
a.to_csv(b/'windows20.csv',index=False,float_format='%.3f')
print('ref',ref,'games',a.match.nunique(),'dropped',dropped)
print(a[a.dur==600][['gpm','passive','farm','tracked','bf','nw10']].describe().round(1))
def show(name,d):
 if not len(d):print(name,'none');return
 g=d.gpm
 x=d.groupby('match').gpm.mean()
 print(name,len(d),len(x),'mean',round(g.mean(),1),'quartiles',g.quantile([.25,.5,.75]).round(1).tolist(),'farm',round(d.farm.mean(),1),'farmMed',round(d.farm.median(),1),'meanbygame',round(x.mean(),1),'medbygame',round(x.median(),1),'AIpct',round(100*(x<ref).mean(),1),'bf%',round(d.share.mean()*100,1),'stdmin',round(d.groupby('t').gpm.mean().mean(),1))
for dur in [600,120,60,30]:
 d=a[a.dur==dur]
 if dur==600:show('all',d)
 for key in ['clean','quiet','solo']:show(str(dur)+key,d[d[key]])
d=a[a.dur==60]
for n in (1000,2000):show(str(n),d[d.clean&(d.foe>=n)])
q=d[d.quiet]
for key,k in [('start',a.nw10.between(4019,5019)),('bfmatch',a.bf.between(680,800)),('same',a.match=='9143741984'),('pre',a.share==0),('post',a.share==1)]:
 show(key,q[k.loc[q.index]])
print(a[(a.match=='9143741984')&(a.dur==600)].to_string(index=False))
print(q.groupby('t').agg(n=('gpm','size'),gpm=('gpm','mean'),farm=('farm','mean'),share=('share','mean')).round(2))
