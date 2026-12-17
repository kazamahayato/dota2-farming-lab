from laststep import *
from rescan_verify import locate
from scipy.stats import spearmanr
def extra():
 zz=tr[(tr.kind=='LJ')&tr.clean]
 print(len(zz))
 v=locate(zz[zz.start!=600]);z=pd.concat([v,y],ignore_index=True)
 data=[]
 for r in games:
  k=int(r['match']);s=int(r['slot']);pos=herotrack(k)
  for u in z[z.match==k].itertuples(index=False):
   t=u.t;pre=pos(t-2)[s];p=pos(t)[s];m=np.array([u.x,u.y]);c=np.array([u.cx,u.cy])+.5
   if pre[0]<=0:continue
   anchor=(camps+.5)[norm(camps+.5-m).argmin()]
   dts=np.r_[np.arange(0,u.first_to_hit,.2),u.first_to_hit]
   pp=np.stack([pos(t+x)[s] for x in dts]);ds=norm(pp-c)
   vdist=norm(np.diff(pp,axis=0))
   rec=dict(match=k,t=t,hero=u.hero,group=u.group,start=u.start,before=u.before,back=int(u.before < -1),forward=int(u.before>1),standing=norm(c-m)-norm(c-p),camp_side=int(norm(c-m)>norm(c-p)),near_side=int(norm(anchor-m)>norm(anchor-p)),local=norm(anchor-pre)-norm(anchor-p),hit=u.first_to_hit,first_range=ds[-1],d_home=norm(c-m),d_near=norm(anchor-m),d_target=u.target,d_available=u.nearest,same=int(norm(c-anchor)<.1),post_jump=int(max(vdist,default=0)>2),move=vdist.sum(),lastdist=norm(pp[-1]-p),same_pre=norm(c-pre),contact=int(u.pvp),side=s//5)
   for rad in [6,8,10]:
    inside=dts[ds<=rad]
    rec['enter'+str(rad)]=min(inside,default=np.nan)
   data.append(rec)
 e=pd.DataFrame(data)
 out(e,'windows')
 print(e.groupby(['start','group']).agg(n=('back','size'),back=('back','mean'),forward=('forward','mean'),before=('before','median'),side=('camp_side','mean'),local=('local','median'),near_side=('near_side','mean'),first=('hit','median')).round(2))
 m=e[e.start==600].copy()
 print(m.groupby('group').agg(enter=('enter8','count'),jump=('post_jump','sum')))
 print(m.groupby(['match','group']).median(numeric_only=True).groupby('group').median().loc[order].T.round(2))
 print(m.groupby('group')[['d_near','d_available','d_home','d_target','same_pre','local','hit','enter8','first_range']].median().round(2).to_string())
if __name__=='__main__':extra()
