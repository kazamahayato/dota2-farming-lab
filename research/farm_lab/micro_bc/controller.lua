-- Single-player VScript adapter. Use one controller state per hero.
local P=require("micro_policy")
local M={}
local function send(h,kind,target,point)
 local order={UnitIndex=h:entindex(),OrderType=kind,Queue=0}
 if target then order.TargetIndex=target:entindex() end
 if point then order.Position=point end
 ExecuteOrderFromTable(order)
end
function M.tick(s,h,focus,onlyLast)
 if PlayerResource:GetPlayerCount()~=1 or GameRules:IsGamePaused() or not h or
    h:IsNull() or not h:IsAlive() or h:GetUnitName()~="npc_dota_hero_antimage" or h:IsIllusion() then return "inactive" end
 local t=GameRules:GetGameTime()
 local f=math.floor(t*30+.5)
 if s.f==f then return "duplicate" end
 if s.hero~=h or not s.f or f<s.f then s.hist={};s.action={};s.hero=h end
 s.f=f
 local xy,dir=h:GetAbsOrigin(),h:GetForwardVector()
 local items={}
 for j=0,5 do
  local i=h:GetItemInSlot(j)
  if i then items[i:GetAbilityName()]=1 end
 end
 local hero={x=xy.x,y=xy.y,fx=dir.x,fy=dir.y,damage=h:GetAverageTrueAttackDamage(nil),
  bat=1.4,agi=h:GetAgility(),age=math.floor((t-h:GetLastAttackTime())*10000+.5)/10000,
  axe=items.item_quelling_blade or 0,fury=items.item_bfury or 0,treads=items.item_power_treads or 0}
 local units={[1]={},[3]={}}
 for _,u in ipairs(FindUnitsInRadius(h:GetTeamNumber(),xy,nil,2150,DOTA_UNIT_TARGET_TEAM_BOTH,
     DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_FOW_VISIBLE,FIND_ANY_ORDER,false)) do
  local name=u:GetUnitName()
  local k
  if u:GetTeamNumber()==4 and name:find("^npc_dota_neutral_") then k=3
  elseif u:GetTeamNumber()~=h:GetTeamNumber() and (name:find("^npc_dota_creep_") or name:find("_siege$")) then k=1 end
  if k and u:IsAlive() and not u:IsInvulnerable() then
   local pos=u:GetAbsOrigin()
   units[k][#units[k]+1]={id=u:entindex(),unit=u,handle=u,x=pos.x,y=pos.y,hp=u:GetHealth(),
    mx=u:GetMaxHealth(),armor=u:GetPhysicalArmorBaseValue(),reach=u:Script_GetAttackRange()}
  end
 end
 for handle,b in pairs(s.hist) do if f-b[#b][1]>32 then s.hist[handle]=nil end end
 local options={}
 for _,k in ipairs({1,3}) do options[k]=P.observe(s.hist,f,hero,units[k]) end
 if h:IsStunned() or h:IsChanneling() or h:IsDisarmed() then return "blocked" end
 if not options[focus] then return "route" end
 local act,c=P.step(s.action,t,focus,options[focus],focus==1 and onlyLast)
 if act=="attack" then send(h,4,c.unit)
 elseif act=="approach" then send(h,1,nil,c.unit:GetAbsOrigin())
 elseif act=="hold" then send(h,10) end
 return act,c
end
return M

