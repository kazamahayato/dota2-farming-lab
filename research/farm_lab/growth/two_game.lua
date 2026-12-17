-- Duo growth
local S={["hero"]={-6283.341,3891.904},["courier"]={-843.341,5442.624},["courHP"]=8.0,["lvl"]=7.0,["xp"]=3992.0,["hp"]=818.0,["mp"]=351.0,["rg"]=86.0,["ug"]=223.0,["nw"]=4519.0,["skills"]={"antimage_mana_break","antimage_blink","antimage_mana_break","antimage_counterspell","antimage_blink","antimage_mana_void","antimage_blink"},["items"]={[1]="item_magic_stick",[2]="item_quelling_blade",[15]="item_tpscroll",[3]="item_power_treads",[16]="item_stonefeather_satchel",[17]="item_enhancement_alert",[5]="item_branches",[0]="item_pers",[6]="item_branches",[4]="item_broadsword"}}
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
local function equip(h)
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

 h:CalculateStatBonus(true)
 ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(3):entindex(),Queue=0})

end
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
 if z.dir==1 and a.TargetIndex then
  local u=EntIndexToHScript(a.TargetIndex)
  if not living(u) or side(z,u:GetAbsOrigin())<0 then return end
 end
 if a.Position then a.Position=safe(z,a.Position) end
 ExecuteOrderFromTable(a)
end
local queue={
 {1000,"item_broadsword"}, {400,"item_recipe_bfury"},
 {150,"item_recipe_magic_wand"}, {450,"item_boots_of_elves"},
 {1000,"item_blade_of_alacrity"}, {550,"item_recipe_yasha"}
}
local function inv(u,name)
 for i=0,8 do
  local a=u:GetItemInSlot(i)
  if a and a:GetAbilityName()==name then return a,i end
 end
end
local function funds(z) return PlayerResource:GetGold(z.pid)+z.spent-z.passive end
local function beginGrowth(z)
 z.h:SetGold(86,true) z.h:SetGold(223,false)
 z.passive=0 z.spent=0 z.index=1 z.pack={}
 z.pre={0,0,0} z.splash=0 z.sidekills=0 z.multi=0 z.choices=0
 z.start=funds(z) z.prev=z.start
 assert(z.start==309,"starting funds")
end
local function progress(z,t)
 local h=z.h
 local pass=math.floor(math.min(600,t-600)*88/60)
 if pass>z.passive then
  local before=PlayerResource:GetGold(z.pid)
  h:ModifyGold(pass-z.passive,true,DOTA_ModifyGold_Unspecified or 0)
  assert(PlayerResource:GetGold(z.pid)-before==pass-z.passive,"passive")
  z.passive=pass
 end
 if t>=1200 then return end
 if h:GetAbilityPoints()>0 and t>(z.train or 0) then
  z.train=t+.5
  for _,k in ipairs({"blink","mana_break","counterspell","mana_void"}) do
   local a=h:FindAbilityByName("antimage_"..k)
   if a and a:GetLevel()<a:GetMaxLevel() and h:GetLevel()>=(k=="mana_void" and 6*(a:GetLevel()+1) or 2*a:GetLevel()+1) then h:UpgradeAbility(a) break end
  end
 end
 if z.eta and t>=z.eta then
  for _,item in ipairs(z.pack) do h:AddItem(item) end
  z.pack={} z.eta=nil z.verify=t+.35
  h:CalculateStatBonus(true)
 end
 if z.verify and t>=z.verify then
  z.verify=nil
  local bf,i=inv(h,"item_bfury")
  if z.sent>=2 and not z.bf then
   assert(bf and i<6,"bfury missing")
   z.bf=t z.pre={z.lh,z.miss,z.wild}
   z.bfGold=funds(z)-z.start
   note(string.format("BF %d t%.1f L%d dmg%.1f G%d lh%d miss%d N%d",z.pid,t,h:GetLevel(),h:GetAverageTrueAttackDamage(nil),z.bfGold,z.lh,z.miss,z.wild))
  end
  if z.sent>=6 then assert(inv(h,"item_yasha"),"yasha missing") end
 end
 local q=queue[z.index]
 if q and not z.eta and not z.verify and PlayerResource:GetGold(z.pid)>=q[1] then
  local item=assert(CreateItem(q[2],h,h),q[2])
  local cost=item:GetCost()
  assert(cost==q[1],q[2].." cost "..cost)
  local before=PlayerResource:GetGold(z.pid)
  h:SpendGold(cost,DOTA_ModifyGold_PurchaseItem or 4)
  assert(before-PlayerResource:GetGold(z.pid)==cost,"purchase")
  z.spent=z.spent+cost z.pack[#z.pack+1]=item
  if z.index~=1 then z.eta=t+21 z.sent=z.index end
  z.index=z.index+1
 end
end
local function finalGrowth(z)
 local u=z.h
 local b=inv(u,"item_bfury") and 1 or 0
 local y=inv(u,"item_yasha") and 1 or 0
 local wand=inv(u,"item_magic_wand") and 1 or 0
 local gold=PlayerResource:GetGold(z.pid)
 print(string.format("XP %d L%d X%d dmg%.1f BF%d W%d Y%d spent%d cash%d pass%d",z.pid,u:GetLevel(),u:GetCurrentXP(),u:GetAverageTrueAttackDamage(nil),b,wand,y,z.spent,gold,z.passive))
 print(string.format("CLEAVE %d picks%d dmg%d kills%d multi%d",z.pid,z.choices,z.splash,z.sidekills,z.multi))
end




local runs,tot,available={},{},{}
local function audit(z,u,kill)
 if not z or z.dir~=1 or not z.bf or not u or u:IsNull() or u:GetTeamNumber()~=4 then return end
 local t,p=now(),z.h:GetAbsOrigin()
 local r=runs[#runs]
 if not r or t-r.last>3 or dist(p,r.p)>850 then
  r={t=t,last=t,p=p,n=0,a=0,h=0,name=u:GetUnitName():sub(18)}
  runs[#runs+1]=r
 end
 r.last=t
 if kill then r.n=r.n+1 else
 r.h=r.h+1
 if not r.hit or t-r.hit>.15 then r.a=r.a+1 r.hit=t end
 end
end
local function details(z)
 local d,k,a,h=0,0,0,0
 for j,r in ipairs(runs) do
 print(string.format("JR %d %.1f %.0f %.0f %.2f %d %d %d %s",j,r.t,r.p.x,r.p.y,r.last-r.t,r.n,r.a,r.h,r.name))
 d=d+r.last-r.t k=k+r.n a=a+r.a h=h+r.h
 end
 print(string.format("JA bf%.1f n%d sec%.2f swings%d hits%d line%d",z.bf or 0,k,d,a,h,z.lh-(z.pre and z.pre[1] or 0)))
 for m,v in pairs(tot) do print(string.format("JM %s %.1f",m,v)) end
end
local R={gold=0,model={},V={},rows={},why={},n=0,skip=0,keep=0,changed=0,single=0,epsilon=0.07}
local function pay(_,a)
 if started and a.player_id_const==0 and a.gold>0 then
  local k=tonumber(a.reason_const or a.reason) or -1
  R.why[k]=(R.why[k] or 0)+a.gold
  if k==(DOTA_ModifyGold_CreepKill or 13) or k==DOTA_ModifyGold_NeutralKill then R.gold=R.gold+a.gold end
 end
 return true
end
local function upload(last)
 local body=table.concat(R.rows,"\n").."\n"..last
 local req=CreateHTTPRequestScriptVM("POST","http://127.0.0.1:18769/step2")
 req:SetHTTPRequestRawPostBody("text/plain",body)
 req:Send(function(r) if r.StatusCode~=200 then print("RL HTTP "..tostring(r.StatusCode)) end end)
end
local function tag(a)
 return a.kind..math.floor(a.x/100).."_"..math.floor(a.y/100)
end
local function stateKey(p,bf)
 return (bf and "B" or "P")..math.floor(p.x/2600).."_"..math.floor(p.y/2600)
end
local function cost(d,ready)
 return math.max(0,d-140-(ready and d>820 and 840 or 0))/335+(ready and d>820 and .35 or 0)
end
local function finish(z,t)
 local a=R.active
 if not a then return end
 local dt=t-a.t
 local g=R.gold-a.g
 local m=R.model[a.key]
 local value=R.V[a.origin] or 0
 local endv=t>=1200 and 0 or R.V[stateKey(z.h:GetAbsOrigin(),z.bf)] or 0
 local rate=(a.g+1200)/(a.t-600+150)
 local delta=g-rate*dt+endv-value
 R.V[a.origin]=value+.18*delta
 if t<1200 and dt>.05 then
  m.n=m.n+1
  m.g=m.g+(g/a.size-m.g)/(3+m.n)
  m.s=m.s+(math.max(.2,dt-a.travel)/a.size-m.s)/(3+m.n)
 end
 R.rows[#R.rows+1]=string.format("A,%d,%.2f,%.2f,%s,%s,%.0f,%.0f,%d,%d,%d,%d,%d,%s,%.3f,%.3f,%.3f,%s,%.3f,%d,%d",R.n,a.t,t,a.id,a.nextid,a.x,a.y,a.size,g,z.lh-a.l,z.wild-a.w,a.skip,a.key,m.g,m.s,delta,a.origin,R.V[a.origin],a.explore,a.rolled)
 R.pending=a.nextunit
 R.active=nil
 if #R.rows%8==0 then pcall(upload,"P,"..R.n) end
end
local function choose(z,t,list,p)
 local targets={}
 local active=R.active
 local found=false
 local ab=z.h:FindAbilityByName("antimage_blink")
 local ready=ab and ab:IsFullyCastable()
 for _,u in ipairs(list) do
  local q=u:GetAbsOrigin()
  local k
  if side(z,q)>=0 and living(u) then
   if u:GetTeamNumber()==2 and lane(u) then k="L"
   elseif u:GetTeamNumber()==4 and u:GetUnitName():find("^npc_dota_neutral_") then k="N" end
  end
  if k then
   local birth=k=="L" and u.GetCreationTime and u:GetCreationTime() or 0
   local a
   for _,v in ipairs(targets) do
    if v.kind==k and math.abs(birth-v.birth)<5 and dist(q,v.p)<(k=="L" and 1150 or 670) then a=v break end
   end
   if not a then
    a={kind=k,p=q,x=q.x,y=q.y,birth=birth,units={},size=0,d=1e9,hp=0}
    targets[#targets+1]=a
   end
   local id=u:entindex()
   a.units[id]=true a.size=a.size+1 a.hp=a.hp+u:GetHealth()
   if dist(p,q)<a.d then a.d=dist(p,q) a.unit=u end
   if active and active.units[id] then found=a end
  end
 end
 if found then
  if found.d<active.low-75 or z.lh+z.wild>active.kills or (z.lastDmg or 0)>active.progress then
   active.progress=t active.low=found.d active.kills=z.lh+z.wild
  end
  if t-active.progress<10 then
   active.units=found.units
   return found
  end
 end
 finish(z,t)
 if #targets==0 then return nil end
 local closest=1e9
 for _,a in ipairs(targets) do
  a.id=tag(a)
  a.key=(z.bf and "B" or "P")..(a.kind=="L" and "L" or (a.hp/a.size>620 and "H" or "N"))
  local m=R.model[a.key]
  if not m then
   m={n=0,g=a.kind=="L" and 44 or a.hp/a.size>620 and 38 or 21,s=(z.bf and 1.45 or 3.1)*math.max(.6,a.hp/a.size/510)}
   R.model[a.key]=m
  end
  a.gain=m.g*a.size a.sec=m.s*a.size a.travel=cost(a.d,ready)
  closest=math.min(closest,a.d)
 end
 local first,second,score=nil,nil,-1e9
 for _,a in ipairs(targets) do
  for _,b in ipairs(targets) do
   if a~=b then
    local dt=a.travel+a.sec+cost(dist(a.p,b.p),a.travel+a.sec>6 and z.h:GetMana()>120)+b.sec
    local s=(a.gain+b.gain+(R.V[stateKey(b.p,z.bf)] or 0))/math.max(.1,dt)
    if s>score then first=a second=b score=s end
   end
  end
 end
 local explore=0
 if not first then first=targets[1] R.single=R.single+1
 elseif RandomFloat(0,1)<R.epsilon then
  first=targets[RandomInt(1,#targets)] explore=1
  if first==second then for _,u in ipairs(targets) do if u~=first then second=u break end end end
 end
 local roll=-1
 if R.pending then
  if living(R.pending) and first.units[R.pending:entindex()] then R.keep=R.keep+1 roll=1
  else R.changed=R.changed+1 roll=0 end
 end
 first.skip=first.d>closest+1 and 1 or 0
 R.skip=R.skip+first.skip R.n=R.n+1
 first.t=t first.g=R.gold first.l=z.lh first.w=z.wild first.origin=stateKey(p,z.bf)
 first.explore=explore first.rolled=roll first.nextid=second and second.id or "-" first.nextunit=second and second.unit
 first.progress=t first.low=first.d first.kills=z.lh+z.wild
 R.active=first
 return first
end
local function result(z,t,edge)
 finish(z,t)
 local line=string.format("Z,%d,%d,%d,%d,%d,%d,%d,%d,%.1f,%d,%d,%.1f,%d,%d,%d",R.n,R.skip,R.keep,R.changed,R.single,R.gold,z.lh,z.wild,z.bf or 0,z.prev-z.start,z.passive,edge,z.clip,z.guard or 0,z.h:GetLevel())
 for k,v in pairs(R.why) do line=line..","..k.."="..v end
 print("RL "..line)
 for k,v in pairs(R.model) do print(string.format("MODEL %s %d %.3f %.3f",k,v.n,v.g,v.s)) end
 pcall(upload,line)
end

local function hook(gm)
 gm:SetModifyGoldFilter(pay,gm)
 gm:SetDamageFilter(function(_,a)
  if not a.entindex_attacker_const or not a.entindex_victim_const then return true end
  local z=heroes[a.entindex_attacker_const]
  if z and started then
   audit(z,EntIndexToHScript(a.entindex_victim_const),false)
   if heroes[a.entindex_victim_const] then return false end
   if z.bf and a.entindex_inflictor_const and a.entindex_inflictor_const>0 then
    local item=EntIndexToHScript(a.entindex_inflictor_const)
    local victim=EntIndexToHScript(a.entindex_victim_const)
    if item and not item:IsNull() and item:GetAbilityName()=="item_bfury" and living(victim) and lane(victim) then
     z.splash=z.splash+1
     if victim:GetHealth()<=a.damage then z.sidekills=z.sidekills+1 end
    end
   end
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
  if lane(u) and (top(u:GetAbsOrigin()) or (z and z.dir==1)) then
   local r=team[5-u:GetTeamNumber()]
   if r then
    if z==r then
     if now()-(r.lastKill or 0)<.06 then r.multi=r.multi+1 end
     r.lastKill=now() r.lh=r.lh+1
    elseif side(r,u:GetAbsOrigin())>0 then
     r.miss=r.miss+1
     local k=e.entindex_attacker and EntIndexToHScript(e.entindex_attacker)
     if k and not k:IsNull() and k:GetUnitName():find("tower") then r.tower=r.tower+1 end
    end
   end
  elseif z and u:GetTeamNumber()==4 then audit(z,u,true) z.wild=z.wild+1 end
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
  if lane(u) and (top(u:GetAbsOrigin()) or (z and z.dir==1)) then l=l+1 elseif u:GetTeamNumber()==4 then w=w+1 end
 end
 note("START "..t.." lane "..l.." jungle "..w)
 for i=2,3 do
  local z=team[i] local u=z.h
  beginGrowth(z)
  note(string.format("team%d p%d L%d agi%.1f dmg%.1f gold%d T2%d",i,z.pid,u:GetLevel(),u:GetAgility(),u:GetAverageTrueAttackDamage(nil),z.start,z.t2:GetHealth()))
  assert(living(z.t2) and u:IsInvulnerable() and math.abs(u:GetAgility()-52.8)<.2 and u:GetLevel()==7,"stats")
 end
 assert(w>0 and l>0,"world")
 started=true
 return true
end


local function lethal(h,u)
 local dmg=math.max(1,h:GetAverageTrueAttackDamage(nil)-3)
 local armor=u:GetPhysicalArmorValue(false)
 local resist=.06*armor/(1+.06*math.abs(armor))
 return math.floor((dmg+5)*(1-resist))
end
local function cone(z,u,p,units,focus)
 if not z.bf then return 0,0 end
 local q=u:GetAbsOrigin()
 local dx,dy=q.x-p.x,q.y-p.y
 local len=math.max(1,math.sqrt(dx*dx+dy*dy))
 dx=dx/len dy=dy/len
 local extra,kills=0,0
 for _,v in ipairs(units) do
  local w=v.u
  if w~=u and living(w) and w:GetTeamNumber()~=z.h:GetTeamNumber() then
   local a=w:GetAbsOrigin()-q
   local along=a.x*dx+a.y*dy
   if along>=-40 and along<=570 and math.abs(a.x*dy-a.y*dx)<145+.32*along then
    local hp=w:GetHealth()
    local hit=math.floor(.38*lethal(z.h,w))
    if hp<=hit then extra=extra+220 kills=kills+1
    elseif hp<=hit+40 and (focus[w:entindex()] or 0)>0 then extra=extra-145
    else extra=extra+math.min(hit,70) end
   end
  end
 end
 return extra,kills
end


local arms={{88, 101, 3, 140, 70, 35, 0, 100, 0.12, 0.22}}
local function act(z,t,h,units)
 local a=arms[1]
 local p=h:GetAbsOrigin()
 local target,rank,close,ready=nil,1e9,nil,false
 local prep,benefit,urgent=nil,-math.huge,false
 local focus={}
 for _,v in ipairs(units) do
  local u=v.u
  if not u:IsNull() and u:IsAlive() and u:GetTeamNumber()==h:GetTeamNumber() then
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
   local cap=lethal(h,u)
   local extra,kills=cone(z,u,p,units,focus)
   local d=(u:GetAbsOrigin()-p):Length2D()
   local f=focus[id] or 0
   if a[5] then
    if f>0 and hp<=cap+a[6]*f then urgent=true end
    local utility=hp+extra+a[10]*((u:GetAbsOrigin()-z.goal):Length2D()-(p-z.goal):Length2D())-.18*d-12*f+(ranged and a[7] or 0)
    if (hp>cap+a[5]+12*f or kills>0) and utility>benefit then prep=u benefit=utility end
   end
   local r=(hp-cap)/(1+a[3]*f)+.04*d
   if hp<=cap then r=-1000+hp-.5*cap-a[3]*10*f+.04*d end
   if hp<=cap then r=r-.7*extra end
   if r<rank then target,rank,close,ready=u,r,d,hp<=cap end
  end
 end
 if not ready and prep and not urgent then target=prep ready=true end
 if z.id then h:Stop() z.id=nil z.moving=nil end
 if not target then return end
 local id=target:entindex()
 if a[8]>0 and (z.dead>=2 or false) then
  local v=target:GetAbsOrigin()
  local aim=v+(z.goal-v):Normalized()*a[8]
  local delay=z.lastDmg and t-z.lastDmg<a[9]
  if (not ready or delay) and (p-aim):Length2D()>28 then
   if z.moving~=id or t-z.lastMove>.13 then
    z.moving=id z.lastMove=t z.moves=z.moves+1
    send(z,{UnitIndex=h:entindex(),OrderType=1,Position=aim,Queue=0})
   end
   return
  end
 end
 if ready then
  if z.bf and cone(z,target,p,units,focus)>0 then z.choices=z.choices+1 end
  z.id=id z.issued=t z.before=z.hits z.orders=z.orders+1
  send(z,{UnitIndex=h:entindex(),OrderType=4,TargetIndex=id,Queue=0})
 elseif close>a[4] then
  if z.moving~=id or t-z.lastMove>.18 then
   z.moving=id z.lastMove=t z.moves=z.moves+1
   send(z,{UnitIndex=h:entindex(),OrderType=1,Position=target:GetAbsOrigin(),Queue=0})
  end
 else
  if z.moving or t-(z.idle or 0)>.1 then
   send(z,{UnitIndex=h:entindex(),OrderType=10,Queue=0})
   z.moving=nil z.idle=t
  end
 end
end



local prior={[2]={{760,8},{5806,32},{1090,10}},[3]={{6149,26},{3415,18},{1046,6}}}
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
 local gold=funds(z)
 local g=gold-z.prev
 local a={z.lh,z.wild,z.miss,z.tower,z.entry}
 local d={}
 for i,v in ipairs(a) do d[i]=v-z.last[i] end
 local r=g-(z.dir<0 and (d[3]*20+d[4]*50+d[5]*6) or 0)
 z.prev=gold z.last=a
 local j=z.arm
 z.count[j]=z.count[j]+1 z.rewards[j]=z.rewards[j]+r
 note(string.format("%02d %d A%d G%d L%d N%d M%d T%d I%d R%d",round,z.h:GetTeamNumber(),z.dir==1 and 0 or j,g,d[1],d[2],d[3],d[4],d[5],r))
end
local function plan(z,t,list)
 if z.dir==1 then
 list=FindUnitsInRadius(3,Vector(0,0,0),nil,FIND_UNITS_EVERYWHERE,DOTA_UNIT_TARGET_TEAM_BOTH,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_NONE,FIND_ANY_ORDER,false)
 end
 local p=z.h:GetAbsOrigin()
 local selected=z.dir==1 and choose(z,t,list,p) or nil
 local visible={}
 for _,u in ipairs(FindUnitsInRadius(z.h:GetTeamNumber(),p,nil,1400,DOTA_UNIT_TARGET_TEAM_ENEMY,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_FOW_VISIBLE,FIND_ANY_ORDER,false)) do visible[u:entindex()]=true end
 local enemy=5-z.h:GetTeamNumber()
 local best,creep,near,wild=1e9,nil,1e9,nil
 local troops,ids={},{}
 local n=0
 for _,u in ipairs(list) do
  local q=u:GetAbsOrigin()
  local d=dist(q,p)
  if lane(u) and (z.dir==1 or top(q)) then
   if d<1700 then troops[#troops+1]={u=u} end
   if u:GetTeamNumber()==enemy then
    if dist(q,z.t2:GetAbsOrigin())<700 and not z.seen[u:entindex()] then
     z.entry=z.entry+1 z.seen[u:entindex()]=true
    end
    if side(z,q)>=0 and (z.dir<0 or (selected and selected.units[u:entindex()])) then
     if d<best then best=d creep=u end
     if d<960 and visible[u:entindex()] then ids[u:entindex()]=true n=n+1 end
    end
   end
  elseif u:GetTeamNumber()==4 and ((z.dir==1 and selected and selected.units[u:entindex()] and side(z,q)>=0) or (z.dir<0 and side(z,q)>60 and q.x< -2400 and q.y> -2150)) and u:GetUnitName():find("^npc_dota_neutral_") then
   local cost=z.dir==1 and d or d+math.max(0,math.abs(q.x+6200)-1800)*.4+u:GetHealth()*.15
   if cost<near then near=cost wild=u end
  end
 end
 z.units=troops z.ids=ids z.dead=math.max(0,4-n)
 z.goal=wild and wild:GetAbsOrigin() or (z.dir==1 and R.active and living(R.active.nextunit) and R.active.nextunit:GetAbsOrigin() or xy(z.camp))
 local mode,target,dest
 local prefer=({0,1,2})[z.arm]
 local risk=creep and dist(creep:GetAbsOrigin(),z.t2:GetAbsOrigin())<1750
 if z.dir==1 then
  if creep and best<=near then
   if n>0 then mode="line" else mode="go" dest=creep:GetAbsOrigin() end
  elseif wild then
   if visible[wild:entindex()] and dist(p,wild:GetAbsOrigin())<750 then mode="camp" target=wild
   else mode="go" dest=wild:GetAbsOrigin() end
  else mode="go" dest=p end
 elseif creep and (risk or best<1050 or prefer==0 or not wild or (prefer==1 and near+650>best) or (prefer==2 and near+1400>best and near>500)) then
  if n>0 then mode="line" else mode="go" dest=creep:GetAbsOrigin() end
 elseif wild and (near<({1850,2850,4900})[z.arm] or creep) then
  if visible[wild:entindex()] and dist(p,wild:GetAbsOrigin())<750 then mode="camp" target=wild
  else mode="go" dest=wild:GetAbsOrigin() end
 else mode="go" dest=xy(z.home) end
 if z.dir==1 and z.bf then
 local m=mode
 if mode=="go" then m=not dest and "unknown" or (dist(dest,xy(z.home))<1 and "home" or (wild and dist(dest,wild:GetAbsOrigin())<1 and "towild" or "toline")) end
 if mode=="line" and wild then m="line_wild" end
 tot[m]=(tot[m] or 0)+t-(z.at or t) z.at=t
 end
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
local edge=1e6
local function run()
 local state=GameRules:State_Get()
 if state>=DOTA_GAMERULES_STATE_POST_GAME then speed(speed0) return nil end
 if state<DOTA_GAMERULES_STATE_PRE_GAME or GameRules:IsGamePaused() then return .1 end
 if not speed0 then speed0=Convars:GetFloat("host_timescale") speed(14) end
 if state<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or not getH() then return .1 end
 local t=now()
 if not started and not prep(t) then return t<580 and .15 or .03 end
 for i=2,3 do progress(team[i],t) end
 if t>=600+round*30 then
  if round>0 then for i=2,3 do logBlock(team[i]) end end
  if round==20 then
   started=false speed(speed0)
   for _,l in ipairs(logs) do if not l:match("^%d") then print("F "..l) end end
   for i=2,3 do
    local z=team[i] z.h:Stop() finalGrowth(z)
    print(string.format("END %d gold%d L%d N%d M%d T%d I%d clip%d B%d T2%d",i,z.prev-z.start,z.lh,z.wild,z.miss,z.tower,z.entry,z.clip,z.blinks or 0,z.t2:GetHealth()))
    print(string.format("SCORE %d %d/%d %d/%d %d/%d",i,z.rewards[1],z.count[1],z.rewards[2],z.count[2],z.rewards[3],z.count[3]))
   end
   result(team[3],t,edge)
   local f=team[3]
   print(string.format("FREE gold%d L%d N%d BF%.1f preG%d preL%d preN%d edge%.1f clip%d guard%d",f.prev-f.start,f.lh,f.wild,f.bf or 0,f.bfGold or 0,f.pre and f.pre[1] or 0,f.pre and f.pre[3] or 0,edge,f.clip,f.guard or 0))
   print("DUO DONE speed "..Convars:GetFloat("host_timescale"))
   return nil
  end
  round=round+1
  for i=2,3 do team[i].arm=i==3 and 1 or selectArm(team[i],round) end
 end
 local list
 if not steps.scan or t>=steps.scan then list=world() steps.scan=t+.13 end
 for i=2,3 do
  local z=team[i] local p=z.h:GetAbsOrigin()
  if i==3 then
   edge=math.min(edge,side(z,p))
   if side(z,p)>=0 and side(z,p)<55 then
    z.h:Stop() z.h:SetAbsOrigin(safe(z,p)) z.target=nil z.id=nil z.guard=(z.guard or 0)+1
   end
  end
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



function Precache(ctx)
 PrecacheUnitByNameSync(heroName,ctx)
end
function Activate()
 local gm=GameRules:GetGameModeEntity()
 gm:SetModifyExperienceFilter(function(_,a) return started or not initializing end,gm)
 gm:SetFreeCourierModeEnabled(true)
 gm:SetCustomGameForceHero(heroName)
 GameRules:SetCustomGameTeamMaxPlayers(2,1)
 GameRules:SetCustomGameTeamMaxPlayers(3,1)
 GameRules:SetCustomGameSetupAutoLaunchDelay(2)
 GameRules:SetHeroSelectionTime(2)
 GameRules:SetStrategyTime(1)
 GameRules:SetShowcaseTime(0)
 GameRules:SetPreGameTime(12)
 GameRules:SetCreepSpawningEnabled(false)
 GameRules:SetGoldPerTick(0)
 hook(gm)
 gm:SetContextThink("FarmEpisode",tick,.25)
 gm:SetContextThink("ResetTeam",function()
  if GameRules:State_Get()>=DOTA_GAMERULES_STATE_HERO_SELECTION then return nil end
  if PlayerResource:GetPlayer(0) then PlayerResource:SetCustomTeamAssignment(0,3) return nil end
  return .1
 end,.1)
end
