local heroName="npc_dota_hero_antimage"
local h,c,units,log,steps=nil,nil,{},{},{}
local idx=0
local initializing=true
local start,done,resetAt=0,0,0
local function gameSecond() return 600+GameRules:GetGameTime()-start end
local function say(s) log[#log+1]=s print("[R600] "..s) end
local function task(f,t) steps[#steps+1]={f,t or .2} end
local function try(n,fn)
 local ok,v=pcall(fn)
 if not ok then say("ERR "..n.." "..tostring(v):sub(-76)) return nil end
 return v
end
local function xy(p) return GetGroundPosition(Vector(p[1],p[2],0),nil) end
local function err(u,p) return (u:GetAbsOrigin()-xy(p)):Length2D() end
local function getH() return PlayerResource:GetSelectedHeroEntity(0) end
local function findC()
 for _,u in ipairs(Entities:FindAllByClassname("npc_dota_courier")) do
  if u:GetTeamNumber()==h:GetTeamNumber() then return u end
 end
 return FindUnitsInRadius(h:GetTeamNumber(),h:GetAbsOrigin(),nil,FIND_UNITS_EVERYWHERE,DOTA_UNIT_TARGET_TEAM_FRIENDLY,DOTA_UNIT_TARGET_COURIER,DOTA_UNIT_TARGET_FLAG_INVULNERABLE,FIND_ANY_ORDER,false)[1]
end
local function clear()
 for _,r in ipairs(units) do if not r.u:IsNull() then UTIL_Remove(r.u) end end
 units={}
end
local function loadHero()
 h=getH()
 say("base id "..h:entindex().." team "..h:GetTeamNumber().." L"..h:GetLevel().." XP"..h:GetCurrentXP())
 initializing=false
 if h:GetCurrentXP()<S.xp then h:AddExperience(S.xp-h:GetCurrentXP(),0,false,true) end
 initializing=true
 local sk={}
 for _,name in ipairs(S.skills) do
  sk[name]=(sk[name] or 0)+1
  local a=h:FindAbilityByName(name)
  if a:GetLevel()<sk[name] then h:UpgradeAbility(a) end
  a:EndCooldown()
 end
 for i=17,0,-1 do
  local item=h:GetItemInSlot(i)
  if item and i~=15 then h:RemoveItem(item) end
 end
 for i=0,17 do
  local name=S.items[i]
  if name and not h:GetItemInSlot(i) then
   try(name,function()
    local a=assert(CreateItem(name,h,h),name)
    h:AddItem(a)
    for j=0,17 do
     if h:GetItemInSlot(j)==a and i~=j then h:SwapItems(j,i) break end
    end
    a:EndCooldown()
   end)
  end
 end
 local scroll=h:GetItemInSlot(15)
 if scroll then scroll:SetCurrentCharges(1) scroll:EndCooldown() end
 h:GetItemInSlot(1):SetCurrentCharges(5)
 h:SetGold(S.rg,true) h:SetGold(S.ug,false)
 h:CalculateStatBonus(true)
 ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(3):entindex(),Queue=0})
 c=findC()
end
local function spawn()
 for _,r in ipairs(S.units) do
  local p={r[3],r[4]}
  local u=CreateUnitByName(r[1],xy(p),false,nil,nil,r[2])
  if u then
   units[#units+1]={u=u,p=p,r=r}
   u:SetBaseMaxHealth(r[6])
   u:SetMaxHealth(r[6])
   u:SetHealth(r[5])
   if r[7]>0 then u:SetBaseDamageMin(r[7]) u:SetBaseDamageMax(r[8]) end
   if r[9]>0 then u:SetMinimumGoldBounty(r[9]) u:SetMaximumGoldBounty(r[10]) end
  end
 end
end
local function towers(damage)
 local all,n=0,0
 for _,u in ipairs(Entities:FindAllByClassname("npc_dota_tower")) do
  local hp=S.tower[u:GetUnitName()]
  all=all+1
  if hp then
   u:SetHealth(damage and 600 or hp)
   if u:GetHealth()==hp then n=n+1 end
  end
 end
 return all,n
end
local function place()
 h:Stop()
 h:SetIdleAcquire(false)
 h:SetAbsOrigin(xy(S.hero))
 h:RemoveModifierByName("modifier_fountain_aura_buff")
 h:SetGold(S.rg,true) h:SetGold(S.ug,false)
 h:SetHealth(S.hp) h:SetMana(S.mp)
 if c then c:Stop() c:SetAbsOrigin(xy(S.courier)) c:SetHealth(S.courHP) end
 for _,v in ipairs(units) do
  if not v.u:IsNull() and v.u:IsAlive() then
   v.u:SetAbsOrigin(xy(v.p)) v.u:SetHealth(v.r[5])
  end
 end
end
local function check(tag)
 local s=""
 for _,name in ipairs({"mana_break","blink","counterspell","mana_void"}) do s=s..h:FindAbilityByName("antimage_"..name):GetLevel() end
 say(string.format("%s L%d XP%d QWER%s gold%d HP%d/%d MP%d/%d err%.2f",tag,h:GetLevel(),h:GetCurrentXP(),s,PlayerResource:GetGold(0),h:GetHealth(),h:GetMaxHealth(),h:GetMana(),h:GetMaxMana(),err(h,S.hero)))
 local m,bad=0,""
 for j=0,17 do
  local a=h:GetItemInSlot(j)
  local name=a and a:GetAbilityName() or nil
  if name==S.items[j] then if name then m=m+1 end
  else bad=bad.." "..j.."="..(name or "-") end
 end
 say(tag.." inventory "..m.."/10 "..bad)
 try("net",function() say(tag.." NW "..PlayerResource:GetNetWorth(0).." RG "..PlayerResource:GetReliableGold(0).." UG "..PlayerResource:GetUnreliableGold(0)) end)
 if c then say(string.format("%s courier hp%d err%.2f",tag,c:GetHealth(),err(c,S.courier))) else say(tag.." NO courier") end
 local l,n,ok,mx,gh=0,0,0,0,0
 for _,v in ipairs(units) do
  local u,r=v.u,v.r
  if not u:IsNull() and u:IsAlive() then
   if r[2]==4 then n=n+1 else l=l+1 end
   local d=err(u,v.p)
   mx=math.max(mx,d)
   if u:GetHealth()==r[5] and u:GetMaxHealth()==r[6] and d<1 and u:GetTeamNumber()==r[2] and u:GetUnitName()==r[1] then ok=ok+1 end
   if u:GetMinimumGoldBounty()==r[9] and u:GetMaximumGoldBounty()==r[10] then gh=gh+1 end
  end
 end
 say(string.format("%s lane%d wild%d exact%d maxErr%.1f bounty%d",tag,l,n,ok,mx,gh))
 return h:GetTeamNumber()==3 and h:GetLevel()==7 and h:GetCurrentXP()==3992 and s=="2311"
  and h:GetHealth()==818 and h:GetMaxHealth()==820 and math.floor(h:GetMana())==351 and h:GetMaxMana()==351
  and err(h,S.hero)<1 and err(c,S.courier)<1 and c:GetHealth()==8 and m==10 and bad==""
  and PlayerResource:GetNetWorth(0)==4519 and PlayerResource:GetReliableGold(0)==86 and PlayerResource:GetUnreliableGold(0)==223
  and n==82 and l==24 and ok==106 and gh==106 and h:GetItemInSlot(1):GetCurrentCharges()==5
  and h:GetItemInSlot(15):GetCurrentCharges()==1 and h:FindAbilityByName("antimage_blink"):IsCooldownReady()
end
local function census(tag)
 local all=FindUnitsInRadius(2,Vector(0,0,0),nil,FIND_UNITS_EVERYWHERE,DOTA_UNIT_TARGET_TEAM_BOTH,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_INVULNERABLE,FIND_ANY_ORDER,false)
 local l,n=0,0
 for _,u in ipairs(all) do
  local name=u:GetUnitName()
  if name:find("^npc_dota_creep_") or name:find("^npc_dota_siege") then l=l+1
  elseif name:find("^npc_dota_neutral_") then n=n+1 end
 end
 say(string.format("%s global %d/%d stats %.1f/%.1f/%.1f stick%d tp%d",tag,l,n,h:GetStrength(),h:GetAgility(),h:GetIntellect(false),h:GetItemInSlot(1):GetCurrentCharges(),h:GetItemInSlot(15):GetCurrentCharges()))
 return l,n
end
local function round(tag)
 task(loadHero,.25)
 task(function()
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(3):entindex(),Queue=0})
  h:SetAbsOrigin(xy(S.hero))
 end,.65)
 task(spawn,.04)
 task(function()
  GameRules:SetTimeOfDay(.26)
  local a,n=towers(false)
  say(tag.." towers "..a.." savedHP "..n.." clock "..math.floor(GameRules:GetDOTATime(false,false)))
  place()
  start=GameRules:GetGameTime()
  local valid=check(tag)
  local l,w=census(tag)
  valid=valid and a==22 and n==6 and l==24 and w==82
  if valid then done=done+1 end
  say(string.format("%s %s train %.2f day %.4f Wcd%.2f dt%.2f",tag,valid and "PASS" or "MISS",gameSecond(),GameRules:GetTimeOfDay(),h:FindAbilityByName("antimage_blink"):GetCooldownTimeRemaining(),start-resetAt))
  initializing=false
 end,.65)
end
task(function()
 h=getH()
 say("API SetDOTATime="..type(GameRules.SetDOTATime).." SetGameTime="..type(GameRules.SetGameTime).." ResetGameTime="..type(GameRules.ResetGameTime))
 say("replace="..type(PlayerResource.ReplaceHeroWithNoTransfer).." setXP="..type(h.SetXP))
end)
round("A")
local function degrade()
task(function()
 resetAt=GameRules:GetGameTime()
 initializing=false
 h:AddExperience(2300,0,false,true)
 h:SetGold(1200,false) h:SetHealth(245) h:SetMana(78)
 h:SetAbsOrigin(Vector(6850,5850,400))
 h:RemoveItem(h:GetItemInSlot(4))
 h:FindAbilityByName("antimage_blink"):StartCooldown(25)
 if c then c:SetAbsOrigin(Vector(6850,5850,400)) end
 towers(true)
 clear()
 GameRules:SetTimeOfDay(.8)
end,.25)
task(function()
 initializing=true
 local l,w=census("dirty")
 say(string.format("dirty L%d XP%d slot4 empty=%s gold%d Wcd%.1f",h:GetLevel(),h:GetCurrentXP(),tostring(h:GetItemInSlot(4)==nil),PlayerResource:GetGold(0),h:FindAbilityByName("antimage_blink"):GetCooldownTimeRemaining()))
 assert(l+w==0,"units left")
 local old=h
 h=PlayerResource:ReplaceHeroWithNoTransfer(0,heroName,0,0)
 say("replaced "..tostring(h~=nil and h~=old))
end,.7)
end
degrade()
round("B")
degrade()
round("C")
task(function()
 say(string.format("Passed %d/3. After %.2f s NW%d XP%d HP%d",done,gameSecond()-600,PlayerResource:GetNetWorth(0),h:GetCurrentXP(),h:GetHealth()))
end)
local function tick()
 if GameRules:State_Get()>=DOTA_GAMERULES_STATE_POST_GAME then return nil end
 if GameRules:State_Get()<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or GameRules:IsGamePaused() or not getH() then return .2 end
 if PlayerResource:GetPlayerCount()~=1 then return nil end
 idx=idx+1
 if steps[idx] then
  try("step"..idx,steps[idx][1])
  return steps[idx][2]
 end
 initializing=false
 for _,s in ipairs(log) do print("[R600] "..s) end
 print("[R600] STOP")
 return nil
end
function Precache(ctx)
 PrecacheUnitByNameSync(heroName,ctx)
end
function Activate()
 local gm=GameRules:GetGameModeEntity()
 gm:SetModifyExperienceFilter(function(_,a) return not initializing end,gm)
 gm:SetFreeCourierModeEnabled(true)
 gm:SetCustomGameForceHero(heroName)
 GameRules:SetCustomGameTeamMaxPlayers(2,0)
 GameRules:SetCustomGameTeamMaxPlayers(3,1)
 GameRules:SetCustomGameSetupAutoLaunchDelay(2)
 GameRules:SetHeroSelectionTime(2)
 GameRules:SetStrategyTime(1)
 GameRules:SetShowcaseTime(0)
 GameRules:SetPreGameTime(2)
 GameRules:SetCreepSpawningEnabled(false)
 GameRules:SetGoldPerTick(0)
 gm:SetContextThink("ResetProbe",tick,.25)
 gm:SetContextThink("ResetTeam",function()
  if GameRules:State_Get()>=DOTA_GAMERULES_STATE_HERO_SELECTION then return nil end
  if PlayerResource:GetPlayer(0) then PlayerResource:SetCustomTeamAssignment(0,3) return nil end
  return .1
 end,.1)
end
