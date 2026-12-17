local H={plans=0,legs=0,long=0,max=0,casts=0,actual=0,save=0,stack=0,ok=0,camps={},routes={},pulls={},revisit=0,across=0}
local function neutral(u)
 return living(u) and u:GetTeamNumber()==4 and u:GetUnitName():find("^npc_dota_neutral_")
end
local function observe(z,t,p,list)
 local b=z.h:FindAbilityByName("antimage_blink")
 local cd=b:GetCooldownTimeRemaining()
 if H.cd and cd>H.cd+1 then H.actual=H.actual+1 end
 H.cd=cd
 if H.pull then
  local a=H.pull
  if t<a.due+.45 then
   if not a.moved then
    z.h:Stop()
    send(z,{UnitIndex=z.h:entindex(),OrderType=1,Position=a.exit,Queue=0})
    z.mode="pull" z.target=nil z.id=nil a.moved=true
   end
   return true
  end
  local old,new=0,0
  for _,u in ipairs(list) do
   if neutral(u) then
    if a.ids[u:entindex()] then old=old+1
    elseif dist(u:GetAbsOrigin(),a.p)<490 and not a.seen[u:entindex()] then new=new+1 end
   end
  end
  if old>0 and new>0 then H.ok=H.ok+1 end
  H.pulls[#H.pulls+1]=string.format("PULL %.1f %.0f %.0f old%d new%d",a.t,a.p.x,a.p.y,old,new)
  H.pull=nil
  if R.active then R.active.progress=t end
 end
 local a=R.active
 local phase=t%60
 if a and a.kind=="N" and phase>=53 and phase<=56.6 and t<1195 and (z.lastDmg or 0)>a.t and t-z.lastDmg<.65 and dist(p,a.p)<510 and not a.pulled then
  local count,seen=0,{}
  for _,u in ipairs(list) do
   if neutral(u) then
    seen[u:entindex()]=true
    if a.units[u:entindex()] then count=count+1 end
   end
  end
  if count>0 then
   local g=living(a.nextunit) and a.nextunit:GetAbsOrigin() or p+Vector(1050,0,0)
   local exit=p+(g-p):Normalized()*1430
   if side(z,exit)<160 then exit=p+Vector(1250,450,0) end
   H.pull={p=a.p,t=t,due=t-phase+60,ids=a.units,seen=seen,exit=safe(z,exit)}
   H.stack=H.stack+1 a.pulled=true
   return observe(z,t,p,list)
  end
 end
 return false
end
local function route(z,t,p,targets,ab)
 local horizon=math.min(60,1200-t)
 local cd=ab:GetCooldownTimeRemaining()
 local cooldown=ab:GetCooldown(math.max(0,ab:GetLevel()-1))
 local refresh=60-t%60
 local laneSeen=false
 for _,a in ipairs(targets) do
  if a.kind=="N" then
   local c
   for _,j in ipairs(H.camps) do if dist(a.p,j.p)<720 then c=j break end end
   if not c then c={p=a.p,id=#H.camps+1} H.camps[#H.camps+1]=c end
   c.seen=t c.key=a.key c.size=a.size c.kind="N"
   a.site=c.id
   local hit,lo,hi=0,0,0
   for _,u in ipairs(a.group) do
    if u.GetMinimumGoldBounty and u.GetMaximumGoldBounty then
     local l,h=u:GetMinimumGoldBounty(),u:GetMaximumGoldBounty()
     if l and h and h>0 then lo=lo+l hi=hi+h hit=hit+1 end
    end
   end
   if hit==a.size then a.gain=.65*(lo+hi)/2+.35*a.gain H.bounds=(H.bounds or 0)+1 end
  elseif a.kind=="L" and top(a.p) then laneSeen=true end
 end
 local opts={}
 for _,a in ipairs(targets) do opts[#opts+1]=a end
 local bf=z.bf and "B" or "P"
 if refresh<horizon then
  for _,c in ipairs(H.camps) do
   local m=R.model[bf..c.key:sub(2)] or R.model[c.key]
   local n=math.min(4,c.size)
   opts[#opts+1]={p=c.p,site=c.id,kind="N",id="R"..c.id,after=refresh,occupied=c.seen==t,sec=m.s*n,gain=m.g*n}
  end
 end
 local lm=R.model[bf.."L"]
 local eta=30-t%30
 if laneSeen then eta=math.max(eta,19) end
 for i=1,2 do
  if eta<horizon then opts[#opts+1]={p=xy(z.home),id="W"..i,kind="L",sec=lm.s*4,gain=lm.g*4,after=eta} end
  eta=eta+30
 end
 local beam={{p=p,dt=0,g=0,cd=cd,used={},path="",length=0,meters=0}}
 local best
 for depth=1,16 do
  local candidates={}
  for _,v in ipairs(beam) do
   for j,a in ipairs(opts) do
    local key=a.site and ((a.after and "r" or "n")..a.site) or "a"..j
    local cleared=a.site and v.used["n"..a.site]
    if not v.used[key] and (depth>1 or not a.after) and (not a.occupied or (cleared and cleared<refresh-1.8)) then
     local d=dist(a.p,v.p)
     for style=0,1 do
      local untilReady=math.max(0,v.cd-v.dt)
      local blink=style==1
      if not blink or d-untilReady*335>820 then
       local travel=math.max(0,d-140)/335
       if blink then travel=untilReady+.35+math.max(0,d-untilReady*335-1100)/335 end
       local arrival=v.dt+travel
       local start=math.max(arrival,a.after or 0)
       local dt=start+a.sec
       local blocked=a.after and a.site and arrival<a.after and dist(v.p,a.p)<550+335*(a.after-v.dt)
       if not blocked and (start<horizon or depth==1) then
        local factor=1
        if a.kind=="L" then factor=math.max(.1,1-math.max(0,start-(a.after or 0)-5)/17) end
        local gain=a.gain*factor*math.max(0,math.min(1,(horizon-start)/math.max(.2,a.sec)))
        local g=v.g+gain
        local value=R.V[stateKey(a.p,z.bf)] or 0
        local nv={p=a.p,g=g,dt=dt,cd=blink and v.dt+untilReady+cooldown or v.cd,prior=v.used,key=key,
         length=depth,meters=v.meters+d,first=v.first or a,second=v.second or (depth==2 and a or nil),
         blink=(depth==1 and blink) or v.blink,travel=v.travel or travel,
         path=v.path..(blink and ">" or ".")..a.id,
         rank=(g+value*.25+75)/(dt+9),final=g+value*.25,across=v.across or a.after}
        candidates[#candidates+1]=nv
        if not best or nv.final>best.final then best=nv end
       end
      end
     end
    end
   end
  end
  if #candidates==0 then break end
  table.sort(candidates,function(a,b)return a.rank>b.rank end)
  beam={}
  for i=1,math.min(18,#candidates) do
   local v=candidates[i]
   if v.dt<horizon then
    v.used={}
    for k,f in pairs(v.prior) do v.used[k]=f end
    v.used[v.key]=v.dt
    beam[#beam+1]=v
   end
  end
  if #beam==0 then break end
 end
 if not best then return targets[1],nil end
 local a=best.first
 a.useBlink=best.blink a.travel=best.travel
 H.plans=H.plans+1 H.legs=H.legs+best.length H.max=math.max(H.max,best.length)
 if best.length>=4 then H.long=H.long+1 end
 if best.path:find("[>.]R") then H.revisit=H.revisit+1 end
 if best.across then H.across=H.across+1 end
 if best.blink then H.casts=H.casts+1 elseif cd<.1 and a.d>820 then H.save=H.save+1 end
 H.routes[#H.routes+1]=string.format("PATH %.1f %.0f %.1f %s",t,best.meters,best.dt,best.path)
 return a,best.second
end
local function reportH()
 for i=1,#H.routes do print(H.routes[i]) end
 for _,l in ipairs(H.pulls) do print(l) end
 for k,v in pairs(R.V) do print(string.format("VALUE %s %.2f",k,v)) end
 print(string.format("PLAN n%d legs%d max%d long%d future%d respawn%d bounds%d",H.plans,H.legs,H.max,H.long,H.across,H.revisit,H.bounds or 0))
 print(string.format("BLINK plan%d actual%d save%d PULL %d/%d",H.casts,H.actual,H.save,H.ok,H.stack))
end
