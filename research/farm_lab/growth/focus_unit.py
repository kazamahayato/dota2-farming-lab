from focus_build import *
import itertools
lua=LuaRuntime()
simulate=lua.execute(focus+"""
return function(values,raw,ratio,use)
 local sw,tail,current=0,0,nil
 while #values>0 and sw<50 do
  local a={}
  for i,v in ipairs(values) do
   local c={}
   for j=1,#values do c[j]=1 end
   a[i]={hp=v,d=100,main=raw,splash=raw*ratio,cover=c}
  end
  local target=use and focusSearch(a,current) or 1
  local hp={}
  assert(a[target])
  sw=sw+1
  tail=#a==1 and tail+1 or 0
  current=nil
  for i,x in ipairs(a) do
   local rem=x.hp-(i==target and x.main or x.splash)
   if rem>0 then
    hp[#hp+1]=rem
    if i==target then current=#hp end
   end
  end
  values=hp
 end
 return sw,tail
end""")
for raw in [145,170,195]:
 rows=[]
 for pattern in [(430,430,530),(600,600,300,300),(900,1100),(500,500,1100),(300,300,550)]:
  for hp in sorted(set(itertools.permutations(pattern))):
   for r in [.38,.44,.50]:
    rows.append([simulate(lua.table_from(hp),raw,r,use) for use in [False,True]])
 print(raw,len(rows),[sum(x[i][0] for x in rows) for i in [0,1]],'improved',sum(x[0][0]>x[1][0] for x in rows),'worse',sum(x[0][0]<x[1][0] for x in rows))
