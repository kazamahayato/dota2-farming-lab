local phase,n,at,s,boot,lines="next",0,0,nil,nil,{}
local function place(u,v)
 u:SetAbsOrigin(xy({v.x,v.y}))
 local a=math.rad(v.yaw)
 u:SetForwardVector(Vector(math.cos(a),math.sin(a),0))
 u:SetHealth(v.hp)
end
local function load()
 h=getH()
 assert(h:GetTeamNumber()==s.team,"team")
 initializing=false
 h:AddExperience(s.xp-h:GetCurrentXP(),0,false,true)
 initializing=true
 for i=17,0,-1 do
  local a=h:GetItemInSlot(i)
  if a and i~=15 then h:RemoveItem(a) end
 end
 for i=0,17 do
  local name=s.items[i]
  if name then
   local a=assert(CreateItem(name,h,h),name)
   h:AddItem(a)
   for j=0,17 do if h:GetItemInSlot(j)==a and j~=i then h:SwapItems(j,i) break end end
   if name=="item_power_treads" then boot=a end
  end
 end
 h:SetIdleAcquire(false)
 h:CalculateStatBonus(true)
 h:SetAbsOrigin(xy({s.x,s.y}))
 h:RemoveModifierByName("modifier_fountain_aura_buff")
end
local function begin(t)
 h:Stop()
 place(h,s)
 local z={ids={},t=t,lh=h:GetLastHits(),hits=0,orders=0,moves=0,dead=0,k=0,aim=0,gold=0,all=0,walk=0,p=h:GetAbsOrigin()}
 active=z
 local bad=0
 for i,name in pairs(s.items) do
  local a=h:GetItemInSlot(i)
  if not a or a:GetAbilityName()~=name then bad=bad+1 end
 end
 local delta=err(h,{s.x,s.y})
 for _,v in ipairs(s.units) do
  local team=v.kind==1 and 5-s.team or s.team
  local u=assert(CreateUnitByName(v.name,xy({v.x,v.y}),false,nil,nil,team),v.name)
  u:SetBaseMaxHealth(v.mx) u:SetMaxHealth(v.mx)
  u:SetBaseDamageMin(v.lo) u:SetBaseDamageMax(v.hi)
  place(u,v)
  units[#units+1]={u=u}
  delta=math.max(delta,err(u,{v.x,v.y}))
  assert(u:GetHealth()==v.hp,"hp")
  if v.kind==1 then z.ids[u:entindex()]=true end
 end
 z.audit=string.format("Q %d t%.1f L%d A%.1f/%.1f D%.1f/%d inv%d pos%.1f",n,t,h:GetLevel(),h:GetAgility(),s.agi,h:GetAverageTrueAttackDamage(nil),s.dmg,bad,delta)
 print(z.audit)
 phase="play"
 act(z,t,h,units)
end
local function run()
 local state=GameRules:State_Get()
 if state>=DOTA_GAMERULES_STATE_POST_GAME or PlayerResource:GetPlayerCount()~=1 then speed(speed0) return nil end
 if state<DOTA_GAMERULES_STATE_PRE_GAME or GameRules:IsGamePaused() then return .1 end
 if not speed0 then speed0=Convars:GetFloat("host_timescale") speed(14) print("SW warm") end
 if state<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or not getH() then return .1 end
 local t=time()
 if phase=="next" then
  if n==#cases*3 then
   speed(speed0)
   for _,l in ipairs(lines) do print(l) end
   print("SW end speed "..Convars:GetFloat("host_timescale")) return nil
  end
  s=cases[n%#cases+1]
  s.team=s.units[1].name:find("goodguys") and 2 or 3
  if s.units[1].kind==1 then s.team=5-s.team end
  if t<s.t-10 then return .1 end
  if n>0 then h=PlayerResource:ReplaceHeroWithNoTransfer(0,heroName,0,0) end
  n=n+1 phase="load" at=t+.85
 elseif phase=="load" and t>=at then
  load() phase="boot" at=t+.4
 elseif phase=="boot" and t>=at then
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=boot:entindex(),Queue=0})
  if not steps.b then steps.b=true at=t+.5 else steps.b=nil phase="wait" at=math.max(s.t,t+6.5) end
 elseif phase=="wait" and t>=at then
  GameRules:SetTimeOfDay(.30)
  begin(t)
 elseif phase=="play" then
  local z=active
  local p=h:GetAbsOrigin()
  z.walk=z.walk+(p-z.p):Length2D() z.p=p
  if z.dead==4 or t-z.t>28 then
   h:Stop() phase="settle" at=t+.4
  else act(z,t,h,units) end
 elseif phase=="settle" and t>=at then
  local z=active
  local line=string.format("W %d %d %d %.2f %.0f %.0f %.0f %d",n,h:GetLastHits()-z.lh,z.k,(z.ms or -1000)/1000,z.walk,z.p.x,z.p.y,z.dead)
  print(line)
  lines[#lines+1]=z.audit lines[#lines+1]=line
  active=nil clear() phase="next"
 end
 return .025
end
local function tick()
 local ok,r=pcall(run)
 if ok then return r end
 speed(speed0) print("SW ERROR "..tostring(r)) return nil
end
