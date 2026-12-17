from legend_score import *
def tag(o):return '线' if o.kind=='L' else site(o.p.x,o.p.y)
paths={}
def evaluate(speed):
 for m,t,a,g,opts in run(speed):
  stack=any(max(b)-min(b)>30 for _,o in opts if o.kind=='N' and not o.after and (b:=[u.GetCreationTime() for _,u in o.group.items()]))
  v=visits(a,t)
  order=[];reason=''
  for n,x,y,s,e in v:
   candidates=[]
   for j,o in opts:
    if (o.kind=='N')!=n or j in order:continue
    d=math.hypot(x-o.p.x,y-o.p.y)
    if n and (site(x,y)!=tag(o) or d>950):continue
    if not n and d>2200:continue
    if o.after is not None and (o.after>s-t+2 or (n and not any(g.pool[k].site==o.site for k in order))):continue
    candidates.append((d+(200 if o.after else 0),j))
   if not candidates:reason='无法匹配'+(site(x,y) if n else '线');break
   order.append(min(candidates)[1])
  tags={o.id:tag(o) for j,o in opts}
  def decode(b):return ''.join(tags[k] for k in re.split('[>.]',b.path)[1:])
  def score(ids):return g.replay(vm.table_from(ids))
  player=score(order) if order else None
  if not player:reason=reason or '无路线'
  if player and player.length<len(order) and player.dt<40:reason=reason or '未能模拟完整顺序'
  ee=a['E'];gold=ee.lane+ee.neutral
  real=gold[ee.t<=t+40].iloc[-1]-gold[ee.t<=t].iloc[-1]
  q=a['Q'];ally=q[q.t.between(t,t+40)].ally.min()
  if stack:reason='疑似叠野'
  if ally<1500:reason='队友近'
  if speed==335:paths[t,m]=g.auto.path
  frozen=[next(j for j,o in opts if o.id==k) for k in re.split('[>.]',paths[t,m])[1:]]
  yield dict(two=score(order[:2]).g if player else None,frozen=score(frozen).g,match=m,t=t,route=''.join(site(x,y) if n else '线' for n,x,y,s,e in v),ai=decode(g.auto),sim=decode(player) if player else '',real=real,player=player.g if player else 0,model=g.auto.g,diff=g.auto.g-player.g if player else None,reason=reason,ally=int(ally),raw=g.auto.path,ref=player.path if player else '',first=score(order[:1]).g if player else None)
if __name__=='__main__':
 for speed in [335,395]:
  df=pd.DataFrame(evaluate(speed))
  df.to_csv(out/f'legend{speed}.csv',index=False,encoding='utf-8-sig')
  if speed==335:print(df.drop(columns=['raw','ref']).round(0).to_string(index=False))
