-- Local test doubles only. No Dota client involved.
local function no() return false end
local function yes() return true end
local function key(k) return function(self) return self[k] end end
PlayerResource={GetPlayerCount=function() return 1 end}
GameRules={IsGamePaused=no,GetGameTime=key("t")}
local common={IsNull=no,IsAlive=yes,IsIllusion=no,IsInvulnerable=no,IsDisarmed=no,IsStunned=no,IsChanneling=no,
 GetUnitName=key("name"),GetTeamNumber=key("team"),GetAbsOrigin=function(self) return self end,
 GetPhysicalArmorBaseValue=key("armor"),Script_GetAttackRange=key("reach"),GetHealth=key("hp"),
 GetMaxHealth=key("mx"),GetBaseAttackTime=key("bat"),GetAverageTrueAttackDamage=key("damage"),
 GetForwardVector=key("dir"),GetLastAttackTime=key("last"),GetAgility=key("agi"),entindex=key("id"),
 GetItemInSlot=function(self,i)
  local a=self.items[i+1]
  if a then return {GetAbilityName=function() return a end} end
 end}
local meta={__index=common}
local hero=setmetatable({name="npc_dota_hero_antimage",team=2,id=-1},meta)
local pool,nearby={},{}
function FindUnitsInRadius() return nearby end
local order
function ExecuteOrderFromTable(o) assert(not order and o.UnitIndex==-1) order=o end
local M=require("micro_controller")
local state={}
return function(k,active,last,f,x,y,yaw,damage,agi,age,bat,axe,fury,treads,raw)
 GameRules.t=f/30
 hero.x,hero.y=x,y
 hero.dir={x=math.cos(math.rad(yaw)),y=math.sin(math.rad(yaw))}
 hero.damage,hero.agi,hero.last,hero.bat=damage,agi,GameRules.t-age,bat
 hero.items={axe==1 and "item_quelling_blade",fury==1 and "item_bfury",treads==1 and "item_power_treads"}
 nearby={}
 for _,a in ipairs(raw) do
  local u=pool[a[1]] or setmetatable({},meta)
  pool[a[1]]=u
  u.id,u.x,u.y,u.hp,u.mx,u.armor,u.reach=a[2],a[3],a[4],a[5],a[6],a[7],a[8]
  u.name=k==1 and "npc_dota_creep_badguys_melee" or "npc_dota_neutral_test"
  u.team=k==1 and 3 or 4
  nearby[#nearby+1]=u
 end
 order=nil
 local act,c=M.tick(state,hero,active and k or 0,last)
 if act=="attack" then
  assert(order.OrderType==4 and order.TargetIndex==c.id)
  return c.id
 elseif act=="approach" then assert(order.OrderType==1 and order.Position.id==c.id)
 elseif act=="hold" then assert(order.OrderType==10)
 else assert(not order) end
 return 0
end

