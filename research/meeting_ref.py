from meeting import *
from scipy.spatial.distance import cdist
a=pd.read_csv(B/'positions.csv')
a['stage']=np.where(a.sec<600,0,np.where(a.sec<1200,1,2))
a['hid']=a['match'].astype(str)+'_'+a.sec.astype(str)
a['darc']=a.narc-a.arc
a['lead']=a.rhp-a.dhp
a['tow0']=np.minimum(a.rtower,25)
a['tow1']=np.minimum(a.dtower,25)
a['age']=a.age.clip(upper=24)
a['time0']=a.sec.clip(upper=2400)
a['phase_s']=np.sin(a.sec*np.pi/15);a['phase_c']=np.cos(a.sec*np.pi/15)
fields=['arc','rn','dn','rhp','dhp','lead','rgap','dgap','age','time0','tow0','tow1','phase_s','phase_c']
scale=np.array([9,2,2,850,850,700,10,10,6,600,10,10,1.4,1.4])
b=a[a.focus==1].sort_values(['match','sec']).drop_duplicates(['match','lane','next_sec']).copy()
c=a[a.focus==0].copy()
def predict(b):
 result=[]
 for lane,q in b.groupby('lane'):
  ctrl=c[c.lane==lane].reset_index(drop=True)
  cval=ctrl[fields].values;matches=ctrl.match.values;darc=ctrl.darc.values
  edge=ctrl.sec.values<600
  tree,arc=roads[lanes.index(lane)]
  for i,r in q.iterrows():
   diff=np.abs(cval-r[fields].values.astype(float))
   ok=(matches!=r.match)&(diff[:,0]<=12)&(diff[:,1:3].max(axis=1)<=2)&(diff[:,3:5].max(axis=1)<=1000)&(diff[:,5]<=850)&(diff[:,6:8].max(axis=1)<=18)&(diff[:,8]<=9)&(diff[:,9]<=720)&(edge==(r.sec<600))
   ids=np.where(ok)[0]
   dist=np.linalg.norm(diff[ids]/scale,axis=1)
   picked=[];gameset=set()
   for j in ids[dist.argsort()]:
    if matches[j] in gameset:continue
    picked.append(j);gameset.add(matches[j])
    if len(picked)>=7:break
   if len(picked)<3:continue
   moved=darc[picked];dest=r.arc+np.median(moved)
   bx=np.interp(dest,arc,tree.data[:,0]);by=np.interp(dest,arc,tree.data[:,1])
   result.append(dict(hid=r.hid,bx=bx,by=by,ctrl=len(picked),pred_shift=np.median(moved)*(1-2*r.side),diff_shift=(r.narc-dest)*(1-2*r.side),separation=math.hypot(bx-r.nx,by-r.ny),iqr=np.ptp(np.percentile(moved,[25,75])),refs=' '.join(ctrl.hid.iloc[picked])))
 return pd.DataFrame(result)
if __name__=='__main__':
 controls=c.drop_duplicates(['match','lane','next_sec']).sample(n=1000,random_state=31)
 # One control can appear in more than one lane at the same second.
 controls=controls.copy();controls.hid=controls.hid+'_'+controls.lane
 cv=controls.merge(predict(controls),on='hid')
 put(cv,'validation')
 print('CV',len(cv),cv.separation.quantile([.25,.5,.75,.9]),'static',cv.length.median())
 b=b.merge(predict(b),on='hid',how='left',validate='1:1')
 b['nearest']=norm(b[['nx','ny']].values[:,None,:]-(camps+.5)).min(axis=1)
 b['nearest_code']=[':'.join(map(str,camps[i])) for i in norm(b[['nx','ny']].values[:,None,:]-(camps+.5)).argmin(axis=1)]
 b['direction']=np.select([b['shift']>10,b['shift']< -10],['前推','回退'],default='附近')
 put(b,'observed')
 allrows=[]
 for v in b.itertuples():
  for x,y in camps:
   pt=[x+.5,y+.5]
   before=math.dist([v.x,v.y],pt);after=math.dist([v.nx,v.ny],pt);base=math.dist([v.bx,v.by],pt)
   allrows.append(dict(match=v.match,group=v.group,hero=v.hero,lane=v.lane,sec=v.sec,next_sec=v.next_sec,nx=v.nx,ny=v.ny,camp=f'{x}:{y}',cx=pt[0],cy=pt[1],distance=after,initial=before,est=base,closer_vs_init=before-after,closer_vs_est=base-after))
 put(pd.DataFrame(allrows),'camp_distances')
 print(b.groupby(['group','stage']).agg(n=('sec','size'),ctrl=('ctrl','count'),length=('length','median'),shift=('shift','median'),farm=('nearest','median'),effect=('diff_shift','median')).round(1))
 print(b[b.bx.notna()&b.interfere.eq(0)].groupby('stage').diff_shift.agg(['size','median','mean']))
 print(b[b.match.eq(9138853611)&b.sec.isin([37,1073])][['sec','bx','by','nx','ny','ctrl','iqr']])
