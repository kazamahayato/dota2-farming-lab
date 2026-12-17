local round=0
local function selectArm(z,n)
 if n==1 and prior[z.h:GetTeamNumber()] then return math.floor((prior[z.h:GetTeamNumber()][1][2]+prior[z.h:GetTeamNumber()][2][2]+prior[z.h:GetTeamNumber()][3][2])/10)%3+1 end
 if n<=6 and not prior[z.h:GetTeamNumber()] then return (n-1+(z.dir==1 and 0 or math.floor((n-1)/3)))%3+1 end
 local best,v=1,-1e9
 for j=1,3 do
  local old=prior[z.h:GetTeamNumber()]
  local c=z.count[j]+(old and old[j][2] or 0)
  local r=(z.rewards[j]+(old and old[j][1] or 0))/math.max(1,c)+115/math.sqrt(math.max(.01,c))
  if r>v then best=j v=r end
 end
 return best
end
local function logBlock(z)
 local gold=PlayerResource:GetGold(z.pid)
 local g=gold-z.prev
 local a={z.lh,z.wild,z.miss,z.tower,z.entry}
 local d={}
 for i,v in ipairs(a) do d[i]=v-z.last[i] end
 local r=g-(z.dir<0 and (d[3]*20+d[4]*50+d[5]*6) or 0)
 z.prev=gold z.last=a
 local j=z.arm
 z.count[j]=z.count[j]+1 z.rewards[j]=z.rewards[j]+r
 note(string.format("%02d %d A%d G%d L%d N%d M%d T%d I%d R%d",round,z.h:GetTeamNumber(),j,g,d[1],d[2],d[3],d[4],d[5],r))
end
local function plan(z,t,list)
 local p=z.h:GetAbsOrigin()
 local visible={}
 for _,u in ipairs(FindUnitsInRadius(z.h:GetTeamNumber(),p,nil,1400,DOTA_UNIT_TARGET_TEAM_ENEMY,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_FOW_VISIBLE,FIND_ANY_ORDER,false)) do visible[u:entindex()]=true end
 local enemy=5-z.h:GetTeamNumber()
 local best,creep,near,wild=1e9,nil,1e9,nil
 local troops,ids={},{}
 local n=0
 for _,u in ipairs(list) do
  local q=u:GetAbsOrigin()
  local d=dist(q,p)
  if lane(u) and top(q) then
   if d<1700 then troops[#troops+1]={u=u} end
   if u:GetTeamNumber()==enemy then
    if dist(q,z.t2:GetAbsOrigin())<700 and not z.seen[u:entindex()] then
     z.entry=z.entry+1 z.seen[u:entindex()]=true
    end
    if side(z,q)>=0 then
     if d<best then best=d creep=u end
     if d<960 and visible[u:entindex()] then ids[u:entindex()]=true n=n+1 end
    end
   end
  elseif u:GetTeamNumber()==4 and side(z,q)>60 and q.x< -2400 and q.y> -2150 and u:GetUnitName():find("^npc_dota_neutral_") then
   local cost=d+math.max(0,math.abs(q.x+6200)-1800)*.4+u:GetHealth()*.15
   if cost<near then near=cost wild=u end
  end
 end
 z.units=troops z.ids=ids z.dead=math.max(0,4-n)
 z.goal=wild and wild:GetAbsOrigin() or xy(z.camp)
 local mode,target,dest
 local prefer=({0,1,2})[z.arm]
 local risk=creep and dist(creep:GetAbsOrigin(),z.t2:GetAbsOrigin())<1750
 if creep and (risk or best<1050 or prefer==0 or not wild or (prefer==1 and near+650>best) or (prefer==2 and near+1400>best and near>500)) then
  if n>0 then mode="line" else mode="go" dest=creep:GetAbsOrigin() end
 elseif wild and (near<({1850,2850,4900})[z.arm] or creep) then
  if visible[wild:entindex()] and dist(p,wild:GetAbsOrigin())<750 then mode="camp" target=wild
  else mode="go" dest=wild:GetAbsOrigin() end
 else mode="go" dest=xy(z.home) end
 if mode=="go" and dist(p,dest)>820 and t-(z.blink or -5)>1 then
  local ab=z.h:FindAbilityByName("antimage_blink")
  if ab and ab:IsFullyCastable() then
   local point=p+(dest-p):Normalized()*math.min(960,dist(p,dest)-140)
   if side(z,point)>145 then
    z.blink=t z.blinks=(z.blinks or 0)+1 z.mode="blink" z.target=nil z.id=nil
    send(z,{UnitIndex=z.h:entindex(),OrderType=5,AbilityIndex=ab:entindex(),Position=point,Queue=0})
    return
   end
  end
 end
 if z.mode~=mode then
  z.h:Stop() z.mode=mode z.id=nil z.moving=nil z.target=nil z.lastOrder=nil
 end
 if mode=="camp" then
  if target~=z.target or t-(z.lastOrder or 0)>1.4 then
   z.target=target z.lastOrder=t
   send(z,{UnitIndex=z.h:entindex(),OrderType=4,TargetIndex=target:entindex(),Queue=0})
  end
 elseif mode=="go" and t-(z.lastOrder or 0)>.4 then
  z.lastOrder=t
  send(z,{UnitIndex=z.h:entindex(),OrderType=1,Position=dest,Queue=0})
 end
end
local function run()
 local state=GameRules:State_Get()
 if state>=DOTA_GAMERULES_STATE_POST_GAME then speed(speed0) return nil end
 if state<DOTA_GAMERULES_STATE_PRE_GAME or GameRules:IsGamePaused() then return .1 end
 if not speed0 then speed0=Convars:GetFloat("host_timescale") speed(14) end
 if state<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or not getH() then return .1 end
 local t=now()
 if not started and not prep(t) then return t<580 and .15 or .03 end
 if t>=600+round*30 then
  if round>0 then for i=2,3 do logBlock(team[i]) end end
  if round==10 then
   started=false speed(speed0)
   for _,l in ipairs(logs) do print("F "..l) end
   for i=2,3 do
    local z=team[i] z.h:Stop()
    print(string.format("END %d gold%d L%d N%d M%d T%d I%d clip%d B%d T2%d",i,z.prev-z.start,z.lh,z.wild,z.miss,z.tower,z.entry,z.clip,z.blinks or 0,z.t2:GetHealth()))
    print(string.format("SCORE %d %d/%d %d/%d %d/%d",i,z.rewards[1],z.count[1],z.rewards[2],z.count[2],z.rewards[3],z.count[3]))
   end
   print("DUO DONE speed "..Convars:GetFloat("host_timescale"))
   return nil
  end
  round=round+1
  for i=2,3 do team[i].arm=selectArm(team[i],round) end
 end
 local list
 if not steps.scan or t>=steps.scan then list=world() steps.scan=t+.13 end
 for i=2,3 do
  local z=team[i] local p=z.h:GetAbsOrigin()
  if side(z,p)<0 then z.clip=z.clip+1 z.h:Stop() z.h:SetAbsOrigin(safe(z,p)) z.target=nil z.id=nil end
  if list and t-(z.blink or -5)>.5 then plan(z,t,list) end
  if z.mode=="line" then act(z,t,z.h,z.units) end
 end
 return .028
end
local function tick()
 local ok,d=pcall(run)
 if ok then return d end
 speed(speed0) started=false print("DUO ERROR "..tostring(d)) return nil
end


