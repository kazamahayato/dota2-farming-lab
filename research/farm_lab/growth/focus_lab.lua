local sets={
 {"fel_beast","fel_beast","ghost"},
 {"dark_troll","dark_troll","dark_troll_warlord"},
 {"polar_furbolg_champion","polar_furbolg_ursa_warrior"},
 {"grown_frog","grown_frog","grown_frog_mage"},
 {"satyr_trickster","satyr_trickster","satyr_soulstealer","satyr_soulstealer"},
 {"harpy_scout","harpy_scout","harpy_storm"},
 {"satyr_soulstealer","satyr_soulstealer","satyr_hellcaller"},
 {"odobenus_footman","odobenus_footman","odobenus_frostmage"},
 {"centaur_outrunner","centaur_outrunner","centaur_khan"},
 {"giant_wolf","giant_wolf","alpha_wolf"}
}
local function dist(a,b) return (a-b):Length2D() end
--FOCUS
local h,idx,z,ls,birth,results,waitUntil,orig,go=nil,0,nil,nil,nil,{},0,nil,false
local function restore()
 if orig then Convars:SetFloat("host_timescale",orig) end
end
local function ground(x,y) return GetGroundPosition(Vector(x,y,0),nil) end
local function begin(t)
 idx=idx+1
 if idx%10==0 then print("TEST "..idx) end
 local pair=math.ceil(idx/2)
 local kit=(pair-1)%#sets+1
 local layout=math.floor((pair-1)/#sets)
 local names=sets[kit]
 z={h=h,new=(idx%2==pair%2),pair=pair,n=0,tail=0,extra=0,orders=0,next=t,first=0}
 ls={}
 local x,y=-5540,5840
 AddFOWViewer(h:GetTeamNumber(),ground(x,y),1200,18,false)
 h:Stop()
 h:SetAbsOrigin(ground(x-345,y))
 h:SetForwardVector(Vector(1,0,0))
 for j,name in ipairs(names) do
  local rad=(j-1)*math.pi*2/#names+layout*1.66+.12
  local p=ground(x+math.cos(rad)*78,y+math.sin(rad)*78)
  local u=assert(CreateUnitByName("npc_dota_neutral_"..name,p,false,nil,nil,4),name)
  u:SetAbsOrigin(p)
  u:SetForwardVector(Vector(-1,0,0))
  ls[j]=u
 end
 birth=t z.next=t+.15
end
local function finish(t,bad)
 h:Stop()
 local sec=(z.focusHit or t)-(z.begin or birth)
 local r={sec,z.n,z.tail,z.extra,(z.begin or t)-birth,z.orders,z.first,bad and 1 or 0}
 results[z.pair]=results[z.pair] or {}
 results[z.pair][z.new and 2 or 1]=r
 for _,u in ipairs(ls) do if not u:IsNull() and u:IsAlive() then UTIL_Remove(u) end end
 ls=nil waitUntil=t+1.5
end
local function report()
 local a,b={0,0,0,0,0,0},{0,0,0,0,0,0}
 local good,w,l=0,0,0
 for i,p in ipairs(results) do
  local x,y=p[1],p[2]
  print(string.format("PAIR %02d   %.2f %d %d %d %.2f %d %d    %.2f %d %d %d %.2f %d %d   %d",i,x[1],x[2],x[3],x[4],x[5],x[6],x[7],y[1],y[2],y[3],y[4],y[5],y[6],y[7],x[8]+2*y[8]))
  if x[8]+y[8]==0 then
   good=good+1
   for j=1,6 do a[j]=a[j]+x[j] b[j]=b[j]+y[j] end
   if x[1]+x[5]>y[1]+y[5]+.1 then w=w+1 elseif x[1]+x[5]<y[1]+y[5]-.1 then l=l+1 end
  end
 end
 print(string.format("COUNT %d W%d L%d Lvl%d DMG%.1f",good,w,l,h:GetLevel(),h:GetAverageTrueAttackDamage(nil)))
 for j=1,6 do print(string.format("MEAN %d %.4f %.4f",j,a[j]/good,b[j]/good)) end
 print("DONE SPEED "..Convars:GetFloat("host_timescale"))
end
local function run()
 local state=GameRules:State_Get()
 if state>=DOTA_GAMERULES_STATE_POST_GAME then restore() return end
 if state<DOTA_GAMERULES_STATE_PRE_GAME then return .1 end
 if not orig then orig=1 Convars:SetFloat("host_timescale",12) end
 if state<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS then return .1 end
 local t=GameRules:GetGameTime()
 if not h then
  h=PlayerResource:GetSelectedHeroEntity(0)
  if not h then return .1 end
  go=true
  for j=h:GetLevel()+1,12 do h:HeroLevelUp(false) end
  go=false
  local a=h:FindAbilityByName("antimage_mana_break")
  a:SetLevel(4)
  for _,item in ipairs({"bfury","magic_wand","power_treads","boots_of_elves"}) do h:AddItemByName("item_"..item) end
  h:CalculateStatBonus(true)
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(2):entindex(),Queue=0})
  h:SetAbsOrigin(ground(-5885,5840))
  GridNav:DestroyTreesAroundPoint(ground(-5540,5840),900,false)
  AddFOWViewer(h:GetTeamNumber(),ground(-5540,5840),1200,18,false)
  waitUntil=t+2
 end
 if t<waitUntil then return .03 end
 if not ls then
  if idx>=60 then restore() report() return end
  begin(t)
 end
 local list,closest,d={},nil,1e6
 for _,u in ipairs(ls) do
  if not u:IsNull() and u:IsAlive() then
   list[#list+1]=u
   local gap=dist(u:GetAbsOrigin(),h:GetAbsOrigin())
   if gap<d then d=gap closest=u end
  end
 end
 if not closest or t-birth>16 then finish(t,closest~=nil or not z.begin) return .03 end
 if t>=z.next then
  z.next=t+.13
  local target=z.new and focusPick(z,t,list,closest) or closest
  if target~=z.target or t-(z.lastOrder or 0)>1.4 then
   z.orders=z.orders+1 z.target=target z.lastOrder=t
   ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=4,TargetIndex=target:entindex(),Queue=0})
  end
 end
 return .028
end
function Precache(ctx)
 PrecacheUnitByNameSync("npc_dota_hero_antimage",ctx)
 for _,s in ipairs(sets) do for _,n in ipairs(s) do PrecacheUnitByNameSync("npc_dota_neutral_"..n,ctx) end end
end
function Activate()
 local gm=GameRules:GetGameModeEntity()
 gm:SetModifyExperienceFilter(function() return go end,gm)
 gm:SetDamageFilter(function(_,e)
  if not h then return true end
  if e.entindex_victim_const==h:entindex() then return false end
  if not ls then return true end
  for j,u in ipairs(ls) do
   if not u:IsNull() and e.entindex_victim_const==u:entindex() then
    if e.entindex_attacker_const~=h:entindex() then return false end
    local t=GameRules:GetGameTime()
    if not z.begin then z.begin=t end
    if not z.focusHit or t-z.focusHit>.15 then z.focusHit=t z.n=z.n+1 z.tail=z.tail+1
    else z.extra=z.extra+1 z.tail=0 end
    if z.n==1 and (e.entindex_inflictor_const or -1)<=0 then z.first=j end
   end
  end
  return true
 end,gm)
 gm:SetCustomGameForceHero("npc_dota_hero_antimage")
 GameRules:SetCustomGameTeamMaxPlayers(2,1)
 GameRules:SetCustomGameTeamMaxPlayers(3,1)
 GameRules:SetCustomGameSetupAutoLaunchDelay(2)
 GameRules:SetHeroSelectionTime(2)
 GameRules:SetStrategyTime(1)
 GameRules:SetShowcaseTime(0)
 GameRules:SetPreGameTime(12)
 GameRules:SetCreepSpawningEnabled(false)
 gm:SetContextThink("focus",function()
  local ok,v=pcall(run)
  if ok then return v end
  restore() print("LAB ERROR "..tostring(v))
 end,.2)
 gm:SetContextThink("join",function()
  if GameRules:State_Get()>=DOTA_GAMERULES_STATE_HERO_SELECTION then return nil end
  if PlayerResource:GetPlayer(0) then PlayerResource:SetCustomTeamAssignment(0,3) return nil end
  return .1
 end,.1)
end

