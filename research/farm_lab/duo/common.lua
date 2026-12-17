local function now() return GameRules:GetDOTATime(false,false) end
local team,bot,heroes,started,speed0={},nil,{},false,nil
local logs={}
local function note(s) print("DUO "..s) logs[#logs+1]=s end
local function speed(x) Convars:SetFloat("host_timescale",x or 1) end
local function living(u) return u and not u:IsNull() and u:IsAlive() end
local function lane(u)
 local k=u:GetUnitName()
 return k:find("^npc_dota_creep_goodguys_") or k:find("^npc_dota_creep_badguys_") or k:find("^npc_dota_goodguys_siege") or k:find("^npc_dota_badguys_siege")
end
local function top(p) return (p.x< -5200 and p.y> -1650) or (p.y>5200 and p.x<1000) end
local function dist(a,b) return (a-b):Length2D() end
local function side(z,p) return z.dir*((p.x+5805)*.25385+p.y-3946) end
local function safe(z,p)
 local d=side(z,p)
 if d>=95 then return p end
 return GetGroundPosition(p+Vector(.25385,1,0)*(z.dir*(95-d)/1.06444),nil)
end
local function send(z,a)
 if a.Position then a.Position=safe(z,a.Position) end
 ExecuteOrderFromTable(a)
end
local function hook(gm)
 gm:SetDamageFilter(function(_,a)
  if not a.entindex_attacker_const or not a.entindex_victim_const then return true end
  local z=heroes[a.entindex_attacker_const]
  if z and started then
   if heroes[a.entindex_victim_const] then return false end
   if now()-(z.lastDmg or -1)>.1 then z.hits=z.hits+1 end
   z.lastDmg=now()
  end
  return true
 end,gm)
 ListenToGameEvent("entity_killed",function(e)
  if not started then return end
  local u=EntIndexToHScript(e.entindex_killed)
  if not u or u:IsNull() then return end
  local z=heroes[e.entindex_attacker]
  if lane(u) and top(u:GetAbsOrigin()) then
   local r=team[5-u:GetTeamNumber()]
   if r then
    if z==r then r.lh=r.lh+1
    elseif side(r,u:GetAbsOrigin())>0 then
     r.miss=r.miss+1
     local k=e.entindex_attacker and EntIndexToHScript(e.entindex_attacker)
     if k and not k:IsNull() and k:GetUnitName():find("tower") then r.tower=r.tower+1 end
    end
   end
  elseif z and u:GetTeamNumber()==4 then z.wild=z.wild+1 end
 end,nil)
end
local function init(z)
 local u=z.h
 z.pid=u:GetPlayerOwnerID()
 heroes[u:entindex()]=z
 u:AddNewModifier(u,nil,"modifier_invulnerable",{})
 u:SetIdleAcquire(false)
 equip(u)
 u:SetAbsOrigin(xy(z.home))
 u:RemoveModifierByName("modifier_fountain_aura_buff")
 z.hits=0 z.orders=0 z.moves=0 z.lh=0 z.miss=0 z.tower=0 z.wild=0 z.entry=0 z.clip=0 z.seen={}
 z.prev=0 z.last={0,0,0,0,0} z.count={0,0,0} z.rewards={0,0,0}
end
local function world()
 return FindUnitsInRadius(3,Vector(-5100,3600,0),nil,7800,DOTA_UNIT_TARGET_TEAM_BOTH,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_NONE,FIND_ANY_ORDER,false)
end
local function prep(t)
 if t>=1 and not bot then
  bot=GameRules:AddBotPlayerWithEntityScript(heroName,"Lane",2,"farm_partner.lua",true)
  assert(living(bot),"missing bot")
  note("bot "..bot:GetUnitName().." player "..bot:GetPlayerOwnerID().." team "..bot:GetTeamNumber())
  assert(bot:GetPlayerOwnerID()>0 and bot:GetTeamNumber()==2,"no second wallet")
  team[3]={h=getH(),dir=1,home={-6220,4560},camp={-4032,4672}}
  team[2]={h=bot,dir=-1,home={-6320,3200},camp={-5056,-192}}
 end
 if t>=510 and not steps.lanes then
  local removed=0
  for _,u in ipairs(Entities:FindAllByClassname("npc_dota_tower")) do
   local k=u:GetUnitName()
   if k:find("tower1_top") then u:ForceKill(false) removed=removed+1 end
   if k:find("tower2_top") then team[u:GetTeamNumber()].t2=u end
  end
  assert(removed==2,"T1 count "..removed)
  GameRules:SetCreepSpawningEnabled(true)
  steps.lanes=true
  note("removed "..removed)
 end
 if t>=586 and not steps.gear then
  for i=2,3 do init(team[i]) end
  steps.gear=true
 end
 if t>=588 and not steps.boot then
  for i=2,3 do
   local u=team[i].h
   ExecuteOrderFromTable({UnitIndex=u:entindex(),OrderType=8,AbilityIndex=u:GetItemInSlot(3):entindex(),Queue=0})
  end
  steps.boot=true
 end
 if t<600 then return false end
 local l,w=0,0
 for _,u in ipairs(world()) do
  if lane(u) and top(u:GetAbsOrigin()) then l=l+1 elseif u:GetTeamNumber()==4 then w=w+1 end
 end
 note("START "..t.." lane "..l.." jungle "..w)
 for i=2,3 do
  local z=team[i] local u=z.h
  z.prev=PlayerResource:GetGold(z.pid) z.start=z.prev
  note(string.format("team%d p%d L%d agi%.1f dmg%.1f gold%d T2%d",i,z.pid,u:GetLevel(),u:GetAgility(),u:GetAverageTrueAttackDamage(nil),z.start,z.t2:GetHealth()))
  assert(living(z.t2) and u:IsInvulnerable() and math.abs(u:GetAgility()-52.8)<.2 and u:GetLevel()==7,"stats")
 end
 assert(w>0 and l>0,"world")
 started=true
 return true
end

