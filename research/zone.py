from spread import *
a=np.load(out/'seconds.npy')
with (out/'zone.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['period','group','seconds','share_pct','zone_gpm'])
 for t,e in [(0,9999),(600,1800)]:
  for g in groups:
   q=a[np.isin(a[:,0],[j for j,r in enumerate(games) if r['group']==g])&(a[:,2]==1)&(a[:,3]>=16)&(a[:,1]>=t)&(a[:,1]<e)]
   b=q[(q[:,4]>=152)&(q[:,5]<104)]
   w.writerow([t,g,len(b),round(100*len(b)/len(q),1),round(b[:,6:].sum()*60/len(b),1)])
