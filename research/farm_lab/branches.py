"""One controlled stress test and same-state alternatives. No future outcomes passed into forecast."""
from lane import *
def point(txy):
 if np.isnan(txy[0]):return None
 return [round(float(v),2) for v in txy]
def troops(z):
 return [[int(row[0]),int(row[1]),round(row[2],2),round(row[3],2),round(row[4])] for row in z if row[4]>0]
def run():
 data=[];branches=[];jobs=[]
 for m,q,tag in [(9143741984,610,'冠绝 · 干扰复盘'),(9143742535,611,'传奇 · 干扰复盘'),(9143742535,721,'传奇 · 远端处理候选'),(9143608145,901,'冠绝 · 自然候选'),(9143609753,1111,'传奇 · 自然候选'),(9143741984,1051,'冠绝 · 自然候选')]:
  g=game(m);f=frames(m);tw=towers(m,g);obs=actual(f,0);z,n=start(f[q],0,tw,q)
  actor=0 if next(r.slot for r in pd.read_csv(HERE/'manifest.csv').itertuples() if r.match==m)>=5 else 1
  # Anchor is a user-defined intervention at the current enemy wave front, except for the forensic case.
  a=z[:n][z[:n,1]!=actor]
  ax,ay=a[a[:,7].argmin() if actor==0 else a[:,7].argmax(),2:4]
  if q==610:ax,ay=78.,150.
  scene=dict(match=m,q=q,tag=tag,anchor=[round(ax,2),round(ay,2)],actor=actor,towers=z[n:,1:4].round(2).tolist(),arms=[])
  real=event(obs[q-31:q+31])
  scene['real']=point(real)
  scene['actual']=[troops(a) for a in obs[q:q+31]]
  state=pd.read_parquet(CACHE/str(m)/'states.parquet',filters=[('q','>=',q),('q','<=',q+30)])
  h=read(m,'H');c=read(m,'C');e=read(m,'E')
  observed=[]
  for t in range(q,q+31):
   def last(v):return v[v.t<=t].iloc[-1]
   a=last(h);b=last(c);d=last(e)
   units=state[(state.q==t)&(state.type==3)]
   monsters=[]
   for k in [(90,158),(96,164)]:
    ci=np.where((camps==k).all(1))[0][0]
    v=units[units.camp==ci]
    monsters.append([len(v),int(v.hp.sum())])
   observed.append(dict(h=[a.x,a.y],c=[b.x,b.y],hp=int(a.hp),mana=int(a.mana),nw=int(d.nw),wallet=int(d.reliable+d.unreliable),level=int(a.level),bonus=int(a.bonus),camps=monsters))
  scene['trail']=observed
  modes=[('自然推进',0,0.),('只补尾刀',1,0.),('尾刀与反补',2,0.),('持续打兵',3,0.),('击杀两只后停手',4,0.),('延迟六秒打兵',3,6.)]
  if q==610:modes.extend([('区域伤害',5,2.8),('短时牵制',6,2.8),('区域伤害与牵制',7,2.8)])
  for label,mode,delay in modes:
   pred,fut,hits=forecast(z,n,0,obs[q-31:q+1],mode,actor,(ax,ay),delay)
   dt,dx=error((*real,*pred))
   case=dict(match=m,q=q,label=label,actor=actor,ax=ax,ay=ay,delay=delay,actions=len(hits),real_dt=real[0],real_x=real[1],real_y=real[2],pred_dt=pred[0],pred_x=pred[1],pred_y=pred[2],err_t=dt,err_xy=dx)
   for cx,cy in [(90,158),(96,164)]:case[f'dist_{cx}_{cy}']=np.hypot(pred[1]-cx-.5,pred[2]-cy-.5)
   branches.append(case)
   for t,target,amt in hits:jobs.append(dict(match=m,q=q,label=label,dt=t,target=int(target),amount=amt))
   scene['arms'].append(dict(name=label,pred=point(pred),trajectory=[troops(y) for y in fut],attacks=hits.round(2).tolist()))
  data.append(scene)
 save(branches,'branches');save(jobs,'branch_actions')
 (CACHE/'viewer.json').write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
 print(pd.DataFrame(branches).query('q==610 or q==721')[['q','label','actions','real_dt','pred_dt','pred_x','pred_y','err_xy']].round(2).to_string(index=False))
if __name__=='__main__':run()
