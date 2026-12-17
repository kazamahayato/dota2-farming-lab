-- Farm control local. Replay parameters above. Tests set up fixtures separately.
local live=nil
local h,report,work,idx=nil,{},{},0
local function out(s) print("[FC] "..s) end
local function note(k,ok,v)
 local s=(ok and "+ " or "! ")..k.." "..tostring(v or "")
 report[#report+1]=s
 out(s)
end
local function task(k,f) work[#work+1]={k,f} end
local function pos(u) return (u or h):GetAbsOrigin() end
local function dist(a,b) return (a-b):Length2D() end
local function now() return GameRules:GetGameTime() end
local function gold() return PlayerResource:GetGold(0) end
local function inv(u,name)
 for i=0,16 do local a=u:GetItemInSlot(i)
 if a and a:GetAbilityName()==name then return a,i end end
 return nil,-1
end
local function submit(n,a,t,p,u)
 assert(orders[n] or u,"no replay action")
 local o={UnitIndex=(u or h):entindex(),OrderType=n,Queue=0}
 if a then o.AbilityIndex=type(a)=="number" and a or a:entindex() end
 if t then o.TargetIndex=type(t)=="number" and t or t:entindex() end
 if p then o.Position=p end
 ExecuteOrderFromTable(o)
end
local function mode(pool,weights)
 local k,m=nil,0
 for _,name in ipairs(pool) do
  local v=weights[name] or 0
  if type(v)=="table" then v=v[1] end
  if v>m then k,m=name,v end
 end
 return assert(k,"no examples")
end
local function buy(pool)
 local name=mode(pool,shop)
 -- Local shop adapter: read engine price, charge and allocate an engine item.
 local cost
 local away=dist(pos(),Vector(-7104,-6088,0))>1400
 local slot=nil
 if away then
  for j=9,14 do if not h:GetItemInSlot(j) then slot=j break end end
  assert(slot,"stash full")
 end
 local item=CreateItem(name,h,h)
 assert(item,"item")
 cost=item:GetCost()
 if cost<=0 or gold()<cost then UTIL_Remove(item) error("cost") end
 h:SpendGold(cost,DOTA_ModifyGold_PurchaseItem or 4)
 h:AddItem(item)
 if away then
  local a,j=inv(h,name)
  assert(a==item,"unexpected combine outside base")
  if j~=slot then h:SwapItems(j,slot) end
 end
 return name
end
local function direction(data,limit)
 local p=pos()
 local best,w=nil,math.huge
 for _,r in ipairs(data) do
  local score=(r[1]-p.x)^2+(r[2]-p.y)^2+.3*(h:GetMana()-r[6])^2
  if r[5]==h:GetTeamNumber()-2 and score<w then best,w=r,score end
 end
 assert(best,"no support")
 if data==tp then return Vector(best[3],best[4],0) end
 local vec=Vector(best[3]-best[1],best[4]-best[2],0)
 return GetGroundPosition(p+vec:Normalized()*math.min(limit,vec:Length2D()),h)
end
local function candidates(focus)
 local picks={}
 local near,low,lf,closest=1e6,1e6,1,nil
 for _,u in ipairs(FindUnitsInRadius(h:GetTeamNumber(),pos(),nil,950,DOTA_UNIT_TARGET_TEAM_BOTH,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_FOW_VISIBLE,FIND_ANY_ORDER,false)) do
  local name=u:GetUnitName()
  local k=u:GetTeamNumber()==4 and 3 or (u:GetTeamNumber()==h:GetTeamNumber() and 2 or 1)
  local hp,mx=u:GetHealth(),u:GetMaxHealth()
  if (not focus or k==focus) and (k==3 or name:find("creep_") or name:find("siege")) and (k~=2 or hp/mx<=.5) and u:IsAlive() and not u:IsInvulnerable() then
   local d=dist(pos(),pos(u))
   local a={k,d,hp,mx,hp/mx}
   if d<near then near,closest=d,a end
   low=math.min(low,hp)
   lf=math.min(lf,hp/mx)
   picks[#picks+1]={unit=u,a=a}
  end
 end
 if not closest then return nil,nil,0 end
 local order=orderPolicy({near,low,#picks,lf,closest[1],closest[3],h:GetMana()})
 local best,s=nil,-1
 for _,r in ipairs(picks) do
  local v=r.a
  v[6],v[7]=v[2]-near,v[3]-low
  local f=rank(v)
  if f>s or (f==s and v[2]<best.a[2]) then s,best=f,r end
 end
 return order,best,#picks,commit({near,low,#picks,lf,closest[1],closest[3],h:GetMana()})
end
local function spawn(name,d,team,hp)
 local u=CreateUnitByName(name,pos()+d,true,nil,nil,team)
 assert(u,name)
 u:SetHealth(hp)
 return u
end
local function courier()
 for _,u in ipairs(Entities:FindAllByClassname("npc_dota_courier")) do
  if u:GetTeamNumber()==h:GetTeamNumber() then return u end
 end
end
local function summary()
 for _,r in ipairs(report) do out(r) end
 out("STOP "..modelID.." tasks "..#work)
end
local function update()
 if GameRules:State_Get()>=DOTA_GAMERULES_STATE_POST_GAME then return nil end
 if GameRules:State_Get()~=DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or GameRules:IsGamePaused() then return .2 end
 if not h then h=PlayerResource:GetSelectedHeroEntity(0) end
 if not h then return .2 end
 if PlayerResource:GetPlayerCount()~=1 or h:GetUnitName()~="npc_dota_hero_antimage" or not h:IsAlive() then out("scene stopped") return nil end
 idx=idx+1
 local a=work[idx]
 if not a then summary() return nil end
 local ok,delay,again=pcall(a[2])
 if not ok then note(a[1],false,tostring(delay):sub(-90)) return .2 end
 if again then idx=idx-1 end
 return delay or .2
end
function Precache(ctx) PrecacheUnitByNameSync("npc_dota_hero_antimage",ctx) end
function Activate()
 local gm=GameRules:GetGameModeEntity()
 gm:SetModifyGoldFilter(function(_,args)
  if live and args.player_id_const==0 and args.gold>0 then
   local key=tostring(args.reason_const or args.reason)
   live.log[key]=(live.log[key] or 0)+args.gold
  end
  return true
 end,gm)
 gm:SetFreeCourierModeEnabled(true)
 gm:SetStashPurchasingDisabled(false)
 gm:SetSendToStashEnabled(true)
 gm:SetCustomGameForceHero("npc_dota_hero_antimage")
 GameRules:SetCustomGameSetupAutoLaunchDelay(1)
 GameRules:SetHeroSelectionTime(2)
 GameRules:SetStrategyTime(2)
 GameRules:SetShowcaseTime(0)
 GameRules:SetPreGameTime(2)
 gm:SetContextThink("FarmControl",update,.25)
 out("START "..modelID)
end
