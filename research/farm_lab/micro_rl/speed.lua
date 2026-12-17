-- Score in game seconds. One missed last hit costs 12 seconds.
local speed0,loaded,ep,stage,at,active,win=nil,false,0,"warm",0,nil,nil
-- melee cap, ranged cap, pressure, approach, buffer, reservation, ranged bonus
local arms={{84,99,3,140},{84,99,3,140,12,0,0},{84,99,3,140,28,12,0},{84,99,3,140,45,22,80},{84,99,3,140,55,25,-90},{84,99,3,140,70,35,0}}
local trainN,testN=48,60
local blocks={}
local initial=701
local A={}
local records={}
for j=1,#arms do A[j]={n=0,g=0,lh=0,ms=0} end
local function time() return GameRules:GetDOTATime(false,false) end
local function speed(v) if v and v>0 then Convars:SetFloat("host_timescale",v) end end
local function emit(s)
 local line="RL "..s
 print(line)
 records[#records+1]=line
end
local function money() return PlayerResource:GetGold(0) end
local function hook(gm)
 gm:SetDamageFilter(function(_,a)
  if active and a.entindex_attacker_const==h:entindex() and active.ids[a.entindex_victim_const] then
   local v=EntIndexToHScript(a.entindex_victim_const)
   if time()-(active.lastDmg or -1)>.10 then
    active.hits=active.hits+1
    if active.id~=a.entindex_victim_const then steps.auto=(steps.auto or 0)+1 end
    if v:GetHealth()>a.damage then
     steps.early=(steps.early or "")..v:GetHealth().."/"..math.floor(a.damage)..","
    end
   end
   active.lastDmg=time()
  end
  return true
 end,gm)
 gm:SetModifyGoldFilter(function(_,a)
  if active and a.player_id_const==0 and a.gold>0 then
   local reason=tonumber(a.reason_const or a.reason)
   if reason==(DOTA_ModifyGold_CreepKill or 13) or reason==13 then active.gold=active.gold+a.gold end
   active.all=active.all+a.gold
   active.reason=reason or -1
  end
  return true
 end,gm)
 ListenToGameEvent("entity_killed",function(e)
  if active and active.ids[e.entindex_killed] then
   active.ids[e.entindex_killed]=nil
   active.dead=active.dead+1 if active.dead==4 then active.ms=math.floor(1000*(time()-active.t)+.5) end
   if e.entindex_attacker==h:entindex() then
    active.k=active.k+1
    if active.id==e.entindex_killed and time()-active.issued<=1.25 then active.aim=active.aim+1 end
   end
  end
 end,nil)
 emit("BOOT")
end
local function choose()
 local best,top=1,-math.huge
 for i,a in ipairs(A) do
  local v=(12000*a.lh-a.ms)/a.n
  if v>top and a.lh>=.9*4*a.n then best,top=i,v end
 end
 return best
end
local function lane(team,ranged,x,y,hp)
 local name="npc_dota_creep_"..(team==2 and "goodguys_" or "badguys_")..(ranged and "ranged" or "melee")
 local p=xy({-6300+x,3600+y})
 local u=assert(CreateUnitByName(name,p,false,nil,nil,team),name)
 local mx=ranged and 312 or 562
 u:SetBaseMaxHealth(mx) u:SetMaxHealth(mx) u:SetHealth(hp or mx)
 u:SetBaseDamageMin(ranged and 23 or 20) u:SetBaseDamageMax(ranged and 27 or 24)
 u:SetMinimumGoldBounty(ranged and 46 or 35) u:SetMaximumGoldBounty(ranged and 55 or 40)
 u:SetForwardVector(Vector(0,team==2 and 1 or -1,0))
 units[#units+1]={u=u}
 return u
end
-- Reserve the next swing for lethal targets, otherwise soften a healthy creep.
local function act(z,t)
 local a=arms[z.j]
 local p=h:GetAbsOrigin()
 local target,rank,close,ready=nil,1e9,nil,false
 local prep,benefit,urgent=nil,-math.huge,false
 local focus={}
 for _,v in ipairs(units) do
  local u=v.u
  if not u:IsNull() and u:IsAlive() and u:GetTeamNumber()==3 then
   local x=u:GetAttackTarget()
   if x and not x:IsNull() then
    local i=x:entindex()
    focus[i]=(focus[i] or 0)+(u:GetMaxHealth()<400 and 1.6 or 1)
   end
  end
 end
 for _,v in ipairs(units) do
  local u=v.u
  if not u:IsNull() and u:IsAlive() and z.ids[u:entindex()] then
   local id=u:entindex()
   if id==z.id and t-z.issued<.95 and z.hits==z.before then return end
   local hp=u:GetHealth()
   local ranged=u:GetMaxHealth()<400
   local cap=ranged and a[2] or a[1]
   local d=(u:GetAbsOrigin()-p):Length2D()
   local f=focus[id] or 0
   if a[5] then
    if f>0 and hp<=cap+a[6]*f then urgent=true end
    local utility=hp-.18*d-12*f+(ranged and a[7] or 0)
    if hp>cap+a[5]+12*f and utility>benefit then prep=u benefit=utility end
   end
   local r=(hp-cap)/(1+a[3]*f)+.04*d
   if hp<=cap then r=-1000+hp-.5*cap-a[3]*10*f+.04*d end
   if r<rank then target,rank,close,ready=u,r,d,hp<=cap end
  end
 end
 if not ready and prep and not urgent then target=prep ready=true end
 if z.id then h:Stop() z.id=nil z.moving=nil end
 if not target then return end
 local id=target:entindex()
 if ready then
  z.id=id z.issued=t z.before=z.hits z.orders=z.orders+1
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=4,TargetIndex=id,Queue=0})
 elseif close>a[4] then
  if z.moving~=id or t-z.lastMove>.18 then
   z.moving=id z.lastMove=t z.moves=z.moves+1
   ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=1,Position=target:GetAbsOrigin(),Queue=0})
  end
 else
  if z.moving or t-(z.idle or 0)>.1 then
   ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=10,Queue=0})
   z.moving=nil z.idle=t
  end
 end
end


local function begin()
 ep=ep+1
 local test=ep>trainN
 local n=ep-trainN
 local j,seed,tag
 if not test then
  j=(ep-1)%#arms+1
  seed=600+math.ceil(ep/#arms)
  tag="train"
 else
  seed=initial+math.floor((n-1)/2)
  local base=n%4==0 or n%4==1
  tag=base and "base" or "test"
  j=base and 1 or win
 end
 h:Stop() h:SetIdleAcquire(false)
 h:SetGold(S.rg,true) h:SetGold(S.ug,false)
 h:SetHealth(S.hp) h:SetMana(S.mp)
 h:SetAbsOrigin(xy({-6300+((seed%2==0) and 145 or -145),3650+seed%3*27}))
 h:SetForwardVector(Vector(0,-1,0))
 for i=0,5 do assert(h:GetItemInSlot(i):GetAbilityName()==S.items[i],"inventory") end
 assert(math.abs(h:GetAgility()-52.8)<.2 and math.abs(h:GetAverageTrueAttackDamage(nil)-98)<=1,"stats")
 assert(h:GetLevel()==S.lvl and money()==S.rg+S.ug,"reset hero")
 local z={j=j,tag=tag,seed=seed,t=time(),money=money(),lh=h:GetLastHits(),k=0,aim=0,gold=0,dead=0,all=0,reason=-1,ids={},state={},orders=0,moves=0,hits=0}
 for q=-1,1 do
  local life=({120+seed*47%169,185+seed*31%171,235+seed*19%203})[(q+1+seed)%3+1]
  local u=lane(2,false,q*78,-45,life)
  z.ids[u:entindex()]=true
  lane(3,false,q*78,52)
 end
 z.ids[lane(2,true,seed%3*55-55,-255,110+seed*39%179):entindex()]=true
 lane(3,true,0,285)
 active=z
 stage="play"
end
local function endwave()
 local z=active
 active=nil
 h:Stop()
 local lh=h:GetLastHits()-z.lh
 local delta=money()-z.money
 local ok=(z.dead==4 and next(z.ids)==nil and z.k==lh and (lh>0 or z.gold==0) and z.gold==delta and z.gold==z.all and lh<=4)
 emit(string.format("W %d %s %d %d %d %d %d %d %d %d %d %d %d %.2f %d %d",ep,z.tag,z.j,z.seed,lh,z.gold,delta,z.k,z.aim,z.orders,z.moves,z.dead,z.reason,time()-z.t,z.all,ok and 1 or 0))
 assert(ok,"gold/kill mismatch")
 if ep<=trainN then
  local a=A[z.j]
  a.ms=a.ms+z.ms
  a.n=a.n+1 a.g=a.g+z.gold a.lh=a.lh+lh
  if ep==trainN then
   win=choose()
   emit("PICK "..win)
   for i,b in ipairs(A) do emit("ARM "..i.." "..b.n.." "..b.g.." "..b.lh) end
  end
 end
 if ep>trainN then
  local i=math.floor((z.seed-initial)/10)*2+(z.tag=="base" and 1 or 2)
  local r=blocks[i] or {lh=0,g=0,ms=0,hits=0,line=""}
  r.lh=r.lh+lh r.g=r.g+z.gold r.hits=r.hits+z.hits r.ms=r.ms+z.ms
  r.line=r.line..lh blocks[i]=r
 end
 print("SW "..ep.." "..z.tag.." "..z.j.." "..lh.." "..z.ms)
 clear()
 stage="rest" at=time()+1.4
end
local function finish()
 for j,a in ipairs(A) do print("S2 arm "..j.." lh "..a.lh.." ms "..a.ms.." G "..a.g) end
 for i,r in ipairs(blocks) do
  print("S2 block "..i.." "..r.line.." lh "..r.lh.." ms "..r.ms.." G "..r.g.." hits "..r.hits)
 end
 print("S2 END seed "..initial.." policy "..win.." HUD "..h:GetLastHits().." speed "..Convars:GetFloat("host_timescale"))
end
local function run()
 local phase=GameRules:State_Get()
 if phase>=DOTA_GAMERULES_STATE_POST_GAME then speed(speed0) return nil end
 if phase<DOTA_GAMERULES_STATE_PRE_GAME or GameRules:IsGamePaused() then return .1 end
 if PlayerResource:GetPlayerCount()~=1 then speed(speed0) return nil end
 if not speed0 then speed0=Convars:GetFloat("host_timescale") speed(14) emit("WARM "..tostring(speed0)) end
 if phase<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or not getH() then return .1 end
 local t=time()
 if t<596 then return .2 end
 if not loaded then
  speed(speed0)
  loadHero()
  h:AddNewModifier(h,nil,"modifier_invulnerable",{})

  h:SetIdleAcquire(false)
  h:SetAbsOrigin(xy({-6300,3650}))
  h:RemoveModifierByName("modifier_fountain_aura_buff")
  loaded=true
  emit("READY "..tostring(t))
  return .5
 end
 if t>=597.5 and t<599 and h:GetAgility()<50 and not steps.boots then
  steps.boots=true
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(3):entindex(),Queue=0})
 end
 if t<600 then return .03 end
 assert(h:IsAlive() and h:IsInvulnerable() and not h:IsDisarmed(),"protection failed")
 if stage=="warm" then
  GameRules:SetTimeOfDay(.25)
  emit(string.format("START %.3f L%d XP%d dmg%.1f agi%.1f",t,h:GetLevel(),h:GetCurrentXP(),h:GetAverageTrueAttackDamage(nil),h:GetAgility()))
  assert(math.abs(h:GetAgility()-52.8)<.2 and math.abs(h:GetAverageTrueAttackDamage(nil)-98)<=1,"bad stats")
  speed(12)
  begin()
 elseif stage=="rest" then
  if ep==trainN+testN then speed(speed0) finish() return nil end
  if t>=at then begin() end
 elseif stage=="play" then
  local z=active
  if z.dead==4 then stage="settle" h:Stop() at=t+.40
  else
   act(z,t)
  end
 elseif stage=="settle" and t>=at then endwave() end
 return .025
end
local function tick()
 local ok,delay=pcall(run)
 if not ok then
  speed(speed0)
  if h then h:Stop() end
  emit("ERROR "..tostring(delay):sub(-180))
  return nil
 end
 return delay
end

