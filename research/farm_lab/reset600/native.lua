-- Separate one-shot native-time test, no artificial time offset.
local function now() return GameRules:GetDOTATime(false,false) end
local function speed() return Convars:GetFloat("host_timescale") end
local firstSpeed=nil
local function setSpeed(x)
 if firstSpeed and firstSpeed>0 then Convars:SetFloat("host_timescale",x) end
end
local function state(tag)
 say(string.format("%s engine=%.3f day=%s tod=%.4f speed=%s gold=%d",tag,now(),tostring(GameRules:IsDaytime()),GameRules:GetTimeOfDay(),tostring(speed()),PlayerResource:GetGold(0)))
end
local function sweep(onlyWild)
 local all=FindUnitsInRadius(2,Vector(0,0,0),nil,FIND_UNITS_EVERYWHERE,DOTA_UNIT_TARGET_TEAM_BOTH,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_INVULNERABLE,FIND_ANY_ORDER,false)
 local k=0
 for _,u in ipairs(all) do
  local name=u:GetUnitName()
  if name:find("^npc_dota_neutral_") or (not onlyWild and (name:find("^npc_dota_creep_") or name:find("_siege$"))) then
   UTIL_Remove(u)
   k=k+1
  end
 end
 say("removed "..k)
end
local function wave()
 local all=FindUnitsInRadius(2,Vector(0,0,0),nil,FIND_UNITS_EVERYWHERE,DOTA_UNIT_TARGET_TEAM_BOTH,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_INVULNERABLE,FIND_ANY_ORDER,false)
 local melee,ranged,siege,hp,n,old,flag=0,0,0,0,0,0,0
 local carry={}
 for _,v in ipairs(units) do if not v.u:IsNull() then carry[v.u:entindex()]=true end end
 for _,u in ipairs(all) do
  local name=u:GetUnitName()
  if name:find("^npc_dota_neutral_") then n=n+1
  elseif name:find("^npc_dota_creep_") or name:find("_siege$") then
   if carry[u:entindex()] then old=old+1
   elseif name:find("siege") then siege=siege+1
   elseif name:find("flagbearer") then flag=flag+1
   elseif name:find("melee") then melee=melee+1 hp=u:GetMaxHealth()
   else ranged=ranged+1 end
  end
 end
 say(string.format("engine %.2f M%d hp%d R%d F%d siege%d restored%d wild%d",now(),melee,hp,ranged,flag,siege,old,n))
end
local schedule={}
local function at(t,f) schedule[#schedule+1]={t,f} end
at(0,function() firstSpeed=firstSpeed or speed() state("start") setSpeed(14) GameRules:SetTimeOfDay(.25) end)
at(2,function() state("warmup") wave() end)
at(8,function() state("wave1") wave() end)
at(300.5,function() state("mid") wave() end)
at(585,function() state("preclear") sweep(false) end)
at(592,wave)
at(596,function() setSpeed(firstSpeed) end)
at(597,function() state("before") wave() loadHero() end)
at(598,function()
 ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(3):entindex(),Queue=0})
 h:SetAbsOrigin(xy(S.hero))
end)
at(599.5,function() wave() GameRules:SetTimeOfDay(.25-0.3/600) end)
at(599.87,function()
 spawn()
 local total,m=towers(false)
 say("towers "..total.." saved "..m)
 place()
 state("placed")
end)
at(600,function()
 place()
 state("cut")
 say("snapshot "..tostring(check("cut")))
 wave()
 initializing=false
end)
at(601.5,function() state("after") wave() end)
at(605,function() state("farming") wave() setSpeed(14) end)
at(607,wave)
at(610,wave)
at(620,wave)
at(631.5,function() state("next") wave() end)
at(638,wave)
at(650,function() sweep(true) end)
at(659,function() wave() end)
at(662,function() setSpeed(firstSpeed) end)
at(663,function() state("finish") wave() end)
local function tick()
 if GameRules:State_Get()>=DOTA_GAMERULES_STATE_POST_GAME then setSpeed(firstSpeed) return nil end
 if GameRules:State_Get()==DOTA_GAMERULES_STATE_PRE_GAME and not firstSpeed and PlayerResource:GetPlayerCount()==1 then
  firstSpeed=speed()
  setSpeed(14)
 end
 if GameRules:State_Get()<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or GameRules:IsGamePaused() or not getH() then return .1 end
 if PlayerResource:GetPlayerCount()~=1 then setSpeed(firstSpeed) return nil end
 local item=schedule[idx+1]
 if not item then
  for _,s in ipairs(log) do print("[N600] "..s) end
  print("[N600] STOP")
  return nil
 end
 if now()>=item[1] then
  idx=idx+1
  try("at"..item[1],item[2])
 end
 return .02
end

