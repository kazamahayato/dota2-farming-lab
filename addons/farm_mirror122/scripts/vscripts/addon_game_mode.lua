-- Duo growth
local S={["hero"]={-6283.341,3891.904},["courier"]={-843.341,5442.624},["courHP"]=8.0,["lvl"]=7.0,["xp"]=3992.0,["hp"]=818.0,["mp"]=351.0,["rg"]=86.0,["ug"]=223.0,["nw"]=4519.0,["skills"]={"antimage_mana_break","antimage_blink","antimage_mana_break","antimage_counterspell","antimage_blink","antimage_mana_void","antimage_blink"},["items"]={[1]="item_magic_stick",[2]="item_quelling_blade",[15]="item_tpscroll",[3]="item_power_treads",[16]="item_stonefeather_satchel",[17]="item_enhancement_alert",[5]="item_branches",[0]="item_pers",[6]="item_branches",[4]="item_broadsword"}}
S.xp=27128 S.items={[16]="item_chipped_vest",[4]="item_power_treads",[3]="item_bfury",[17]="item_enhancement_alert",[1]="item_manta",[6]="item_magic_wand",[15]="item_tpscroll",[0]="item_wraith_band",[2]="item_skadi"}
S.skills={"antimage_mana_break","antimage_blink","antimage_mana_break","antimage_counterspell","antimage_blink","antimage_mana_void","antimage_blink","antimage_blink","antimage_mana_break","antimage_mana_break","antimage_counterspell","antimage_mana_void","antimage_counterspell"}
local snapshot={{"npc_dota_neutral_fel_beast",-3952.06,4776.78,490,490,17,20},
{"npc_dota_neutral_odobenus_frostmage",-2613.79,3886.37,690,690,33,36},
{"npc_dota_neutral_satyr_soulstealer",2050.15,7856.22,690,690,17,20},
{"npc_dota_neutral_ancient_frog_mage",-851.84,4953.25,1340,1340,54,58},
{"npc_dota_neutral_froglet",-4298.43,8170.25,790,790,26,31},
{"npc_dota_neutral_dark_troll",-4809.65,3926.18,590,590,18,21},
{"npc_dota_neutral_satyr_soulstealer",-6388.51,7750.81,690,690,17,20},
{"npc_dota_neutral_satyr_trickster",-6398.57,7853.50,390,390,16,19},
{"npc_dota_neutral_grown_frog_mage",334.16,7692.79,990,990,38,43},
{"npc_dota_neutral_froglet",-4306.78,8094.18,790,790,26,31},
{"npc_dota_neutral_fel_beast",-3913.78,4828.25,490,490,17,20},
{"npc_dota_neutral_satyr_trickster",2019.78,7945.54,390,390,16,19},
{"npc_dota_neutral_satyr_soulstealer",1957.90,7872.50,690,690,17,20},
{"npc_dota_neutral_satyr_trickster",2041.34,8020.12,390,390,16,19},
{"npc_dota_neutral_odobenus_footman",-2581.07,3827.32,590,590,19,24},
{"npc_dota_neutral_dark_troll",1082.04,2603.60,590,590,18,21},
{"npc_dota_neutral_dark_troll",-4886.57,3925.29,590,590,18,21},
{"npc_dota_neutral_ghost",-3881.47,4772.56,590,590,24,27},
{"npc_dota_neutral_satyr_trickster",-6333.12,7887.16,390,390,16,19},
{"npc_dota_neutral_dark_troll_warlord",-4832.00,3872.00,1190,1190,41,48},
{"npc_dota_neutral_odobenus_footman",-2534.09,3902.07,590,590,19,24},
{"npc_dota_neutral_odobenus_frostmage",1245.07,4123.78,690,690,33,36},
{"npc_dota_neutral_grown_frog",344.44,7637.12,990,990,38,43},
{"npc_dota_neutral_froglet_mage",-4249.91,8137.15,790,790,26,31},
{"npc_dota_neutral_odobenus_footman",1280.28,4191.97,590,590,19,24},
{"npc_dota_neutral_satyr_soulstealer",-6426.71,7805.90,690,690,17,20},
{"npc_dota_neutral_grown_frog",-909.25,4998.63,990,990,38,43},
{"npc_dota_neutral_dark_troll_warlord",1146.38,2615.69,995,1190,41,48},
{"npc_dota_neutral_odobenus_footman",1204.79,4191.41,590,590,19,24},
{"npc_dota_neutral_dark_troll",1024.06,2502.59,590,590,18,21},
{"npc_dota_neutral_ancient_frog",-831.22,5024.56,1340,1340,54,58},
{"npc_dota_neutral_grown_frog",348.72,7771.56,990,990,38,43}}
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
 

 h:CalculateStatBonus(true)
 ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(4):entindex(),Queue=0})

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
 if t>=1858 then return end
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
local function tag(a)
 return a.kind..math.floor(a.x/100).."_"..math.floor(a.y/100)
end
local function stateKey(p,bf)
 return (bf and "B" or "P")..math.floor(p.x/2600).."_"..math.floor(p.y/2600)
end
local function cost(d,ready)
 local walk=math.max(0,d-140)/335
 return ready and math.min(walk,.35+math.max(0,d-140-840)/335) or walk
end
local dry={rows={},last=600,peak=0}
dry.gaps={}
local function recordGap(t)
 local g={t=t,d=t-dry.last}
 dry.last=t
 dry.gaps[#dry.gaps+1]=g
end
local function traceMovement(z,t,p)
 local a=R.active
 if not a then return end
 local row=a.trace
 if not row then
  row={p=p,x=p.x,y=p.y,moved=0,peak=0,last=t,still=0,stall=0,casts=z.blinks or 0,orders=z.orders or 0}
  a.trace=row
 end
 local d=dist(p,row.p)
 row.moved=row.moved+d
 row.peak=math.max(row.peak,dist(p,Vector(row.x,row.y,0)))
 if d<1 then row.still=row.still+t-row.last else row.still=0 end
 row.stall=math.max(row.stall,row.still)
 row.last=t row.p=p
end
local E={n=0,old=0,new=0,win=0,cd=0,diff=0,tries=0,carry=0,eta=0,wrong=0,early=0,earlyL=0,earlyN=0}
local function landing(z,a,origin)
 if not a.center then return a.p end
 local q=a.center
 local d=dist(q,origin)
 if d>1 then q=q+(origin-q)*(math.min(d,110)/d) end
 if side(z,q)<55 then return a.p end
 return q
end
local enableTempo=true
local T={all={},pre={},post={},full={},miss=0,unhit=0,api=0,arrivals=0,road=0,windup=0,errRoad=0,errWind=0}
local stable,added,short,extraCount,delay,missing,stableErr,stableOld,stableN=0,0,0,0,0,0,0,0,0
local function predictCamp(z,a,interval,raw)
 local maxHits,sum,plain,spread=0,0,0,0
 for _,u in ipairs(a.group) do
  local armor=u:GetPhysicalArmorValue(false)
  local factor=1-.06*armor/(1+.06*math.abs(armor))
  local hp=u:GetHealth()/factor
  local burn=math.min(40,u:GetMana()*.5)
  local hits=math.ceil(hp/(raw+10+burn))
  maxHits=math.max(maxHits,hits)
  sum=sum+hits
  spread=spread+dist(u:GetAbsOrigin(),a.center)
  plain=plain+hp
 end
 local count=a.size
 local overlap=math.max(.15,math.min(.85,.88-spread/count/550))
 local swings=sum
 if z.bf and count>1 then
  local parallel=plain/(raw+10+raw*.48*(count-1)*overlap)
  swings=math.min(sum,math.max(maxHits,parallel+.45))
 end
 local work=math.max(0,swings-1)*interval+.13*(count-1)
 a.work=.8*work+.2*math.max(0,a.sec-.55)
 a.wind=.22+interval*.32
 a.newSec=a.work+a.wind
end
local function scoreTempo(a,z)
 if not a.newSec then return end
 if not a.lastKill then T.miss=T.miss+1 return end
 if not a.hitAt then T.unhit=T.unhit+1 return end
 local elapsed=a.killTime-a.t
 if a.original then
  if a.extra>0 then
   added=added+1 extraCount=extraCount+a.extra
   if a.origTime then delay=delay+a.killTime-a.origTime else missing=missing+1 end
  end
  if a.origKills<a.size then short=short+1
  else
   stableN=stableN+1
   stableErr=stableErr+math.abs(a.origTime-a.t-a.travel-a.newSec)
   stableOld=stableOld+math.abs(a.origTime-a.t-a.travel-a.sec)
   if a.extra==0 then stable=stable+1 end
  end
 end
 local toHit=a.hitAt-a.t
 local work=elapsed-toHit
 local travel=a.travel
 if a.arrived and a.arrived<=a.hitAt then
  T.arrivals=T.arrivals+1
  T.road=T.road+a.arrived-a.t
  T.windup=T.windup+a.hitAt-a.arrived
  T.errRoad=T.errRoad+math.abs(travel-(a.arrived-a.t))
  T.errWind=T.errWind+math.abs(a.wind-(a.hitAt-a.arrived))
 end
 local old=travel+a.sec
 local new=travel+a.newSec
 local function add(r)
  r.n=(r.n or 0)+1
  r.old=(r.old or 0)+math.abs(elapsed-old)
  r.new=(r.new or 0)+math.abs(elapsed-new)
  r.win=(r.win or 0)+(math.abs(elapsed-new)<math.abs(elapsed-old) and 1 or 0)
  r.hit=(r.hit or 0)+math.abs(toHit-travel-a.wind)
  r.work=(r.work or 0)+math.abs(work-a.work)
  r.bias=(r.bias or 0)+new-elapsed
  r.move=(r.move or 0)+toHit
  r.clear=(r.clear or 0)+work
  r.hitBias=(r.hitBias or 0)+travel+a.wind-toHit
  r.splash=(r.splash or 0)+(a.cleave or 0)
 end
 add(T.all) add(a.key:sub(1,1)=="B" and T.post or T.pre)
 if a.matched==a.size then add(T.full) end
end
local function timeReport()
 for _,key in ipairs({"pre","post","full","all"}) do
  local r=T[key]
  if r.n then
   local n=r.n
   print(string.format("ERR %s %d old %.2f new %.2f win %d bias %.2f",key,n,r.old/n,r.new/n,r.win,r.bias/n))
   print(string.format("PART %s hit %.2f work %.2f avg %.2f %.2f bias %.2f splash %d",key,r.hit/n,r.work/n,r.move/n,r.clear/n,r.hitBias/n,r.splash))
  end
 end
 print(string.format("IDS same %d added %d short %d extra %d delay %.1f missing %d",stable,added,short,extraCount,delay,missing))
 print(string.format("ORIG %d old %.2f new %.2f",stableN,stableOld/math.max(1,stableN),stableErr/math.max(1,stableN)))
 local k=math.max(1,T.arrivals)
 print(string.format("NEAR %d road %.2f wind %.2f errors %.2f %.2f",T.arrivals,T.road/k,T.windup/k,T.errRoad/k,T.errWind/k))
 print("LOST "..T.miss.." nohit "..T.unhit.." fallback "..T.api)
end

local F={checks=0,leave=0,paid=0,coins=0,remain=0,short=0,casts=0,near=0}
local function finish(z,t)
 local a=R.active
 if not a then return end
 local dt=t-a.t
 local g=R.gold-a.g
 if a.divert then
  local earned=(R.why[13] or 0)-a.divert
  F.coins=F.coins+earned
  if earned>0 then F.paid=F.paid+1 end
 end
 if not a.partial and a.exit and a.lastKill and a.kind=="N" then
  local old,new=dist(a.lastKill,a.p),dist(a.lastKill,a.exit)
  E.n=E.n+1 E.old=E.old+old E.new=E.new+new
  if new<old then E.win=E.win+1 end
  if (a.estCD<.1)~=(a.lastCD<.1) then E.wrong=E.wrong+1 end
  E.eta=E.eta+math.abs(a.killTime-a.t-a.estTime)
  E.cd=E.cd+math.abs(a.estCD-a.lastCD)
 end
 if not a.partial then scoreTempo(a,z) end
 local tr=a.trace
 if tr and g==0 and dt>=3 then
  local p=z.h:GetAbsOrigin()
  dry.rows[#dry.rows+1]=string.format("DRY %.1f %.1f %s %.0f %.0f %.0f %.0f walk%.0f still%.1f blink%d %s",
   a.t,t,a.id,tr.x,tr.y,p.x,p.y,tr.moved,tr.stall,(z.blinks or 0)-tr.casts,tostring(z.mode)..' mana'..math.floor(z.h:GetMana()))
 end
 local m=R.model[a.key]
 if a.planned and a.initial==a.counter.actual then a.counter.missed=(a.counter.missed or 0)+1 end
 local value=R.V[a.origin] or 0
 local endv=t>=1858 and 0 or R.V[stateKey(z.h:GetAbsOrigin(),z.bf)] or 0
 local rate=(a.g+1200)/(a.t-600+150)
 local delta=g-rate*dt+endv-value
 R.V[a.origin]=value+.18*delta
 if not a.partial and t<1858 and dt>.05 then
  m.n=m.n+1
  m.g=m.g+(g/a.size-m.g)/(3+m.n)
  m.s=m.s+(math.max(.2,dt-a.travel)/a.size-m.s)/(3+m.n)
 end
 R.rows[#R.rows+1]=string.format("A,%d,%.2f,%.2f,%s,%s,%.0f,%.0f,%d,%d,%d,%d,%d,%s,%.3f,%.3f,%.3f,%s,%.3f,%d,%d",R.n,a.t,t,a.id,a.nextid,a.x,a.y,a.size,g,z.lh-a.l,z.wild-a.w,a.skip,a.key,m.g,m.s,delta,a.origin,R.V[a.origin],a.explore,a.rolled)
 R.pending=a.nextunit
 R.active=nil

end
R.model={PH={n=8,g=34.74,s=5.47},PL={n=15,g=33.17,s=3.51},PN={n=10,g=20,s=3.07},BL={n=38,g=47.65,s=2.0},BN={n=28,g=19.62,s=1.24},BH={n=34,g=35.3,s=2.47}}
local H={plans=0,legs=0,long=0,max=0,casts=0,actual=0,save=0,stack=0,ok=0,camps={},routes={},pulls={},revisit=0,across=0}
local function neutral(u)
 return living(u) and u:GetTeamNumber()==4 and u:GetUnitName():find("^npc_dota_neutral_")
end
local road={{-7111.8,-4536.2,0.0},{-7050.6,-4469.4,90.6},{-6992.3,-4399.7,181.5},{-6936.4,-4327.6,272.7},{-6882.7,-4253.3,364.4},{-6830.9,-4177.1,456.5},{-6781.3,-4098.7,549.3},{-6734.7,-4017.3,643.1},{-6692.8,-3931.2,738.8},{-6656.7,-3839.3,837.5},{-6627.0,-3741.0,940.3},{-6603.6,-3636.4,1047.4},{-6585.9,-3526.1,1159.1},{-6573.6,-3410.4,1275.5},{-6567.0,-3289.0,1397.1},{-6565.6,-3162.4,1523.7},{-6567.9,-3032.1,1654.0},{-6570.1,-2901.9,1784.3},{-6568.0,-2776.0,1910.1},{-6558.5,-2657.5,2029.0},{-6542.2,-2545.8,2141.9},{-6523.1,-2436.9,2252.5},{-6506.6,-2325.4,2365.2},{-6496.5,-2207.5,2483.5},{-6492.3,-2083.7,2607.4},{-6489.7,-1958.3,2732.8},{-6483.1,-1836.9,2854.4},{-6468.6,-1723.4,2968.8},{-6446.3,-1617.7,3076.9},{-6419.7,-1516.3,3181.7},{-6393.5,-1414.5,3286.8},{-6371.7,-1308.3,3395.2},{-6356.0,-1196.0,3508.6},{-6346.1,-1077.9,3627.1},{-6340.6,-955.4,3749.7},{-6337.9,-830.1,3875.0},{-6336.7,-703.3,4001.9},{-6336.3,-575.7,4129.5},{-6336.4,-447.6,4257.6},{-6337.1,-318.9,4386.2},{-6338.7,-189.3,4515.9},{-6342.1,-57.9,4647.3},{-6348.6,76.6,4782.0},{-6359.9,215.9,4921.7},{-6377.2,361.2,5068.1},{-6401.1,513.1,5221.9},{-6430.9,670.9,5382.4},{-6464.0,832.0,5546.9},{-6497.1,993.1,5711.4},{-6526.9,1150.9,5871.9},{-6550.8,1302.8,6025.7},{-6568.1,1448.1,6172.1},{-6579.3,1587.3,6311.8},{-6585.8,1721.8,6446.4},{-6589.0,1853.0,6577.6},{-6589.9,1981.9,6706.5},{-6589.0,2109.0,6833.6},{-6585.8,2233.8,6958.5},{-6579.3,2355.3,7080.2},{-6568.1,2472.1,7197.5},{-6550.8,2582.8,7309.5},{-6526.9,2686.9,7416.3},{-6497.1,2785.1,7519.0},{-6464.0,2880.0,7619.4},{-6430.9,2974.9,7719.9},{-6401.1,3073.1,7822.6},{-6377.2,3177.2,7929.4},{-6359.9,3287.9,8041.4},{-6348.6,3404.6,8158.7},{-6342.0,3526.0,8280.2},{-6338.3,3650.3,8404.6},{-6336.0,3776.0,8530.3},{-6333.7,3901.7,8656.1},{-6330.0,4026.0,8780.4},{-6323.4,4147.4,8902.0},{-6312.1,4264.1,9019.3},{-6294.8,4374.8,9131.3},{-6270.7,4478.7,9238.0},{-6240.7,4576.7,9340.4},{-6206.8,4670.8,9440.5},{-6171.8,4763.8,9539.8},{-6137.9,4857.9,9639.8},{-6105.5,4953.5,9740.8},{-6072.9,5048.9,9841.6},{-6036.1,5140.1,9940.0},{-5990.9,5222.9,10034.3},{-5933.6,5293.6,10125.3},{-5862.9,5350.9,10216.3},{-5780.1,5396.1,10310.6},{-5688.9,5432.9,10409.0},{-5593.5,5465.5,10509.7},{-5497.8,5497.8,10610.8},{-5403.5,5531.5,10710.9},{-5310.0,5566.0,10810.5},{-5214.8,5598.8,10911.2},{-5114.8,5626.8,11015.1},{-5007.5,5647.5,11124.4},{-4892.4,5660.4,11240.2},{-4771.4,5667.4,11361.4},{-4648.5,5672.5,11484.4},{-4528.8,5680.8,11604.3},{-4417.2,5697.2,11717.1},{-4316.3,5724.3,11821.7},{-4225.0,5761.0,11920.0},{-4139.4,5803.4,12015.6},{-4053.6,5845.6,12111.2},{-3962.2,5882.2,12209.6},{-3862.3,5910.3,12313.4},{-3753.4,5929.4,12424.0},{-3636.9,5940.9,12541.1},{-3515.1,5947.1,12663.1},{-3390.0,5950.0,12788.1},{-3263.3,5951.3,12914.9},{-3135.8,5951.8,13042.4},{-3007.9,5951.9,13170.2},{-2880.0,5952.0,13298.2},{-2752.0,5952.0,13426.2},{-2624.0,5952.0,13554.2},{-2496.0,5952.0,13682.2},{-2368.0,5952.0,13810.2},{-2240.0,5952.0,13938.2},{-2111.9,5951.9,14066.3},{-1983.6,5951.6,14194.5},{-1855.0,5951.0,14323.2},{-1725.3,5949.3,14452.8},{-1593.9,5945.9,14584.3},{-1459.4,5939.4,14719.0},{-1320.2,5928.2,14858.6},{-1175.2,5911.2,15004.7},{-1023.8,5887.8,15157.8},{-867.4,5859.4,15316.8},{-709.0,5829.0,15478.0},{-552.9,5800.9,15636.7},{-403.1,5779.1,15788.1},{-262.1,5766.1,15929.6},{-130.2,5762.2,16061.6},{-4.9,5764.9,16186.9},{117.1,5770.9,16309.1},{238.8,5777.2,16431.0},{361.3,5782.7,16553.5},{483.4,5788.6,16675.8},{603.4,5796.6,16796.1},{720.8,5807.2,16913.9},{837.0,5819.0,17030.8},{955.5,5828.5,17149.6},{1079.3,5832.7,17273.5},{1209.5,5830.5,17403.8},{1344.1,5823.9,17538.5},{1478.9,5817.1,17673.4},{1609.7,5814.3,17804.3},{1735.1,5816.9,17929.8},{1856.9,5823.1,18051.7},{1979.4,5828.6,18174.3},{2107.2,5828.8,18302.1},{2242.6,5821.4,18437.7},{2384.2,5807.8,18579.9},{2527.2,5792.8,18723.8},{2665.3,5782.7,18862.2},{2792.4,5783.6,18989.3},{2904.5,5799.5,19102.5},{3000.4,5831.6,19203.7},{3081.9,5878.1,19297.5},{3152.4,5935.6,19388.5},{3216.0,6000.0,19479.0},{3276.4,6067.6,19569.6},{3336.2,6135.8,19660.3},{3396.8,6203.2,19751.0},{3458.4,6269.6,19841.6},{3521.1,6334.9,19932.1},{3584.5,6399.5,20022.6},{3648.2,6463.8,20113.1},{3712.1,6527.9,20203.6},{3776.0,6592.0,20294.1},{3840.0,6656.0,20384.6},{3904.0,6720.0,20475.1},{3968.0,6784.0,20565.7}}
local function forecast(t,list)
 local left,right,li,ri
 for _,u in ipairs(list) do
  if living(u) and lane(u) then
   local q=u:GetAbsOrigin()
   if (q.x< -5200 and q.y> -4700) or (q.y>4850 and q.x<4300) then
    local d,s=1300*1300,nil
    for _,r in ipairs(road) do
     local ds=(r[1]-q.x)^2+(r[2]-q.y)^2
     if ds<d then d=ds s=r[3] end
    end
    if s then
     if u:GetTeamNumber()==2 and (not left or s>left) then left=s li=u:entindex() end
     if u:GetTeamNumber()==3 and (not right or s<right) then right=s ri=u:entindex() end
    end
   end
  end
 end
 local span=road[#road][3]
 local lag=(30-t%30)*325
 left=left or -lag
 right=right or span+lag
 local best,pt=1e9,nil
 for _,r in ipairs(road) do
  local d=math.abs(r[3]-(left+right)/2)
  if d<best then best=d pt=Vector(r[1],r[2],0) end
 end
 H.meet=pt H.eta=math.max(0,(right-left-500)/650)
 H.front=li
 H.other=ri
end

local opp={}
local survival={
{1.0000,0.9094,0.7992,0.6882,0.5841,0.4889,0.4142,0.3483,0.2873,0.2397,0.1970,0.1601,0.1309,0.1066,0.0899,0.0723,0.0614,0.0534,0.0455,0.0404,0.0364,0.0323,0.0283,0.0243,0.0213,0.0193},
{1.0000,0.7938,0.6415,0.5336,0.4538,0.3827,0.3196,0.2723,0.2387,0.2047,0.1830,0.1577,0.1386,0.1208,0.1043,0.0890,0.0702,0.0563,0.0473,0.0384,0.0320,0.0305,0.0302,0.0300,0.0286,0.0260},
{1.0000,0.5778,0.3284,0.2021,0.1568,0.1280,0.1103,0.0957,0.0826,0.0715,0.0624,0.0547,0.0481,0.0424,0.0363,0.0317,0.0281,0.0249,0.0204,0.0153,0.0138,0.0092,0.0082,0.0081,0.0080,0.0079},
{1.0000,0.3151,0.0974,0.0533,0.0402,0.0318,0.0249,0.0215,0.0180,0.0153,0.0137,0.0124,0.0114,0.0107,0.0097,0.0082,0.0076,0.0061,0.0052,0.0042,0.0036,0.0036,0.0024,0.0018,0.0015,0.0014},
{1.0000,0.2170,0.0776,0.0461,0.0318,0.0247,0.0183,0.0140,0.0120,0.0099,0.0072,0.0056,0.0050,0.0048,0.0046,0.0045,0.0043,0.0035,0.0034,0.0033,0.0032,0.0024,0.0023,0.0016,0.0015,0.0015},
{1.0000,0.9703,0.8952,0.8071,0.7232,0.6479,0.5731,0.5126,0.4641,0.4217,0.3819,0.3480,0.3216,0.2929,0.2651,0.2435,0.2246,0.2053,0.1865,0.1705,0.1568,0.1441,0.1310,0.1192,0.1089,0.0986},
{1.0000,0.9351,0.8188,0.6938,0.5915,0.5024,0.4333,0.3754,0.3087,0.2707,0.2395,0.2166,0.1905,0.1711,0.1553,0.1395,0.1194,0.1081,0.0997,0.0892,0.0832,0.0764,0.0726,0.0695,0.0650,0.0612},
{1.0000,0.8967,0.7017,0.5281,0.3783,0.2848,0.2204,0.1823,0.1580,0.1326,0.1117,0.0955,0.0828,0.0710,0.0591,0.0535,0.0463,0.0403,0.0353,0.0321,0.0271,0.0237,0.0208,0.0186,0.0176,0.0173},
{1.0000,0.8118,0.4275,0.1966,0.1159,0.0820,0.0613,0.0504,0.0406,0.0350,0.0296,0.0251,0.0222,0.0204,0.0183,0.0159,0.0146,0.0131,0.0109,0.0086,0.0072,0.0064,0.0061,0.0051,0.0048,0.0046},
{1.0000,0.6548,0.2526,0.1242,0.0800,0.0556,0.0389,0.0261,0.0204,0.0165,0.0135,0.0119,0.0098,0.0087,0.0085,0.0078,0.0072,0.0066,0.0065,0.0055,0.0040,0.0039,0.0030,0.0029,0.0028,0.0023},
{1.0000,0.9847,0.9405,0.8703,0.7898,0.7192,0.6513,0.5880,0.5308,0.4769,0.4315,0.3906,0.3539,0.3235,0.2959,0.2685,0.2468,0.2284,0.2120,0.1977,0.1843,0.1722,0.1604,0.1504,0.1402,0.1297},
{1.0000,0.9674,0.8894,0.7803,0.6744,0.5877,0.5146,0.4469,0.3845,0.3394,0.2994,0.2657,0.2351,0.2112,0.1928,0.1771,0.1611,0.1454,0.1304,0.1171,0.1068,0.0966,0.0918,0.0848,0.0781,0.0745},
{1.0000,0.9658,0.8541,0.7105,0.5988,0.4936,0.4037,0.3283,0.2698,0.2286,0.1978,0.1699,0.1443,0.1259,0.1105,0.0956,0.0841,0.0738,0.0648,0.0566,0.0486,0.0412,0.0325,0.0274,0.0253,0.0222},
{1.0000,0.9553,0.7929,0.5149,0.2996,0.1974,0.1434,0.1124,0.0913,0.0729,0.0639,0.0575,0.0501,0.0437,0.0389,0.0348,0.0295,0.0266,0.0249,0.0222,0.0183,0.0151,0.0124,0.0100,0.0084,0.0071},
{1.0000,0.8996,0.5952,0.3243,0.1970,0.1298,0.0959,0.0780,0.0615,0.0499,0.0390,0.0331,0.0266,0.0225,0.0179,0.0164,0.0162,0.0141,0.0109,0.0088,0.0074,0.0061,0.0053,0.0052,0.0051,0.0050},
{1.0000,0.9931,0.9697,0.9269,0.8617,0.7831,0.7049,0.6288,0.5544,0.4885,0.4303,0.3709,0.3255,0.2836,0.2498,0.2190,0.1927,0.1694,0.1498,0.1330,0.1197,0.1074,0.0968,0.0857,0.0763,0.0680},
{1.0000,0.9965,0.9758,0.9321,0.8688,0.8029,0.7352,0.6721,0.6043,0.5286,0.4607,0.4019,0.3487,0.2983,0.2631,0.2234,0.1927,0.1657,0.1396,0.1160,0.0980,0.0836,0.0745,0.0639,0.0569,0.0499},
{1.0000,0.9921,0.9597,0.8923,0.7970,0.6877,0.5895,0.5028,0.4302,0.3687,0.3165,0.2689,0.2339,0.2024,0.1725,0.1490,0.1303,0.1116,0.0947,0.0835,0.0759,0.0657,0.0572,0.0501,0.0417,0.0346},
{1.0000,0.9841,0.9043,0.7335,0.4862,0.3097,0.2219,0.1724,0.1375,0.1150,0.0935,0.0775,0.0672,0.0593,0.0514,0.0448,0.0410,0.0368,0.0336,0.0311,0.0279,0.0244,0.0200,0.0175,0.0150,0.0121},
{1.0000,0.9566,0.7957,0.6172,0.4137,0.2965,0.2101,0.1658,0.1323,0.0964,0.0764,0.0591,0.0446,0.0406,0.0315,0.0174,0.0138,0.0129,0.0121,0.0087,0.0081,0.0075,0.0069,0.0065,0.0035,0.0031},
{1.0000,0.9989,0.9923,0.9724,0.9395,0.8909,0.8313,0.7678,0.7037,0.6426,0.5861,0.5327,0.4808,0.4291,0.3806,0.3387,0.3033,0.2699,0.2414,0.2153,0.1932,0.1745,0.1575,0.1429,0.1292,0.1165},
{1.0000,0.9987,0.9911,0.9668,0.9303,0.8763,0.8187,0.7628,0.7036,0.6480,0.5861,0.5279,0.4700,0.4198,0.3777,0.3362,0.2962,0.2572,0.2240,0.1919,0.1647,0.1412,0.1228,0.1060,0.0930,0.0823},
{1.0000,0.9942,0.9721,0.9140,0.8346,0.7065,0.5876,0.4975,0.4334,0.3760,0.3292,0.2919,0.2560,0.2202,0.1971,0.1796,0.1580,0.1390,0.1229,0.1057,0.0899,0.0773,0.0640,0.0553,0.0491,0.0432},
{1.0000,0.9896,0.9128,0.7837,0.6008,0.3709,0.2718,0.2193,0.1778,0.1581,0.1386,0.1199,0.1088,0.0956,0.0772,0.0599,0.0553,0.0517,0.0472,0.0416,0.0360,0.0347,0.0303,0.0280,0.0247,0.0224},
{1.0000,0.9518,0.8565,0.6506,0.5123,0.3439,0.2755,0.2581,0.2105,0.1488,0.1208,0.1100,0.1004,0.0753,0.0674,0.0602,0.0538,0.0480,0.0428,0.0381,0.0340,0.0303,0.0271,0.0242,0.0217,0.0195},
{1.0000,0.9986,0.9942,0.9809,0.9577,0.9220,0.8702,0.8079,0.7499,0.6958,0.6453,0.5983,0.5535,0.5090,0.4651,0.4225,0.3827,0.3485,0.3180,0.2910,0.2645,0.2375,0.2159,0.1956,0.1760,0.1575},
{1.0000,0.9987,0.9894,0.9726,0.9440,0.8943,0.8382,0.7751,0.7103,0.6584,0.6090,0.5586,0.5127,0.4646,0.4132,0.3688,0.3309,0.2980,0.2621,0.2325,0.2066,0.1846,0.1643,0.1424,0.1234,0.1090},
{1.0000,0.9906,0.9860,0.9365,0.8944,0.8309,0.7021,0.5966,0.5098,0.4480,0.3858,0.3519,0.3033,0.2721,0.2511,0.2276,0.2197,0.2089,0.1882,0.1626,0.1470,0.1241,0.1062,0.1032,0.0904,0.0751},
{1.0000,0.9611,0.9236,0.8693,0.7797,0.7515,0.6878,0.5687,0.4912,0.3966,0.3821,0.3691,0.3573,0.3269,0.2780,0.2300,0.2222,0.2152,0.2089,0.2032,0.1982,0.1741,0.1702,0.1667,0.1637,0.1413},
{1.0000,0.9236,0.8502,0.7821,0.7216,0.6663,0.6185,0.5386,0.5020,0.4318,0.3264,0.2240,0.2009,0.1796,0.1607,0.1435,0.1282,0.1145,0.1021,0.0909,0.0811,0.0722,0.0646,0.0578,0.0518,0.0464}
}
local X={life={},loss={},n=0,tests=0,err=0,old=0,untilT=0,decisions=0,order=0}
local function sense(t,list)
 if t<X.untilT then return end
 X.untilT=t+.34
 X.allies={}
 for _,u in ipairs(list) do
  if living(u) and lane(u) and top(u:GetAbsOrigin()) then
   if u:GetTeamNumber()==3 then
    X.allies[#X.allies+1]=u:GetAbsOrigin()
   else
    local i=u:entindex()
    local hp=u:GetHealth()
    local r=X.life[i]
    if not r or t-r.t>2 then r={t=t,hp=hp,dps=0} X.life[i]=r end
    local dt=t-r.t
    if dt>.1 then
     local w=math.exp(-dt/1.6)
     r.dps=r.dps*w+(1-w)*math.max(0,r.hp-hp)/dt
     r.hp=hp r.t=t
    end
   end
  end
 end
end
local function curve(m)
 if m.hp>600 or m.hp>=m.mx then return nil end
 local d=m.dps
 local k=(d<=10 and 1 or d<=25 and 2 or d<=50 and 3 or d<=85 and 4 or 5)
 return survival[5*(math.ceil(m.hp/100)-1)+k]
end
local function deadlines(a,t)
 local line={}
 local pressure=0
 for _,p in ipairs(X.allies or {}) do
  if dist(p,a.group[1]:GetAbsOrigin())<900 then pressure=pressure+1 end
 end
 local sum=0
 for _,u in ipairs(a.group) do
  local r=X.life[u:entindex()] or {}
  local hp=u:GetHealth()
  local dps=r.dps or 0
  local price=44
  if u.GetMinimumGoldBounty and u.GetMaximumGoldBounty then
   local v=(u:GetMinimumGoldBounty()+u:GetMaximumGoldBounty())*.5
   if v>0 then price=v end
  end
  local p=u:GetAbsOrigin()
  local tower=dist(p,team[3].t2:GetAbsOrigin())<800
  line[#line+1]={hp=hp,mx=u:GetMaxHealth(),dps=dps,r=r,v=price,tower=tower}
  sum=sum+dps
 end
 table.sort(line,function(a,b) return a.hp/(12+a.dps)<b.hp/(12+b.dps) end)
 local rate=math.max(35,math.min(235,math.max(pressure,pressure==0 and 4 or 0)*19+.4*sum))
 local elapsed=pressure>0 and 0 or (a.eta or H.eta or 0)
 for _,m in ipairs(line) do
  local d=math.max(rate,m.tower and 185 or 0)
  elapsed=elapsed+m.hp/d
  m.ttl=math.min(elapsed,m.hp/math.max(1,m.dps))
  m.curve=curve(m)
  if m.curve then X.order=X.order+1 end
  if not m.r.due and m.ttl<24 then
   m.r.due=t+m.ttl m.r.ref=t+(a.eta or 0)+13.5
  end
 end
 a.dead=line
 a.gain=0
 for _,m in ipairs(line) do a.gain=a.gain+m.v end
 X.n=X.n+1
end
local function remaining(a,arrival)
 local total=0
 for _,m in ipairs(a.dead) do
  local spread=math.min(4,.8+m.ttl*.2)
  local keep=math.max(0,math.min(1,.5+(m.ttl-arrival-.5)/(2*spread)))
  if m.curve then
   local when=math.min(25,arrival+.5)
   local i=math.floor(when)
   local prob=m.curve[i+1]+(when-i)*((m.curve[i+2] or 0)-m.curve[i+1])
   local w=m.tower and .2 or .7
   keep=(1-w)*keep+w*prob*math.max(0,math.min(1,(32-arrival)/7))
  end
  total=total+m.v*keep
 end
 return total/math.max(1,a.gain)
end
local function calibrate(u,z,t)
 local r=X.life[u:entindex()]
 X.life[u:entindex()]=nil
 if not r or not r.due or z==team[3] or dist(team[3].h:GetAbsOrigin(),u:GetAbsOrigin())<850 then return end
 X.tests=X.tests+1 X.err=X.err+math.abs(t-r.due) X.old=X.old+math.abs(t-r.ref)
end
local function summary()
 local counts={0,0,0,0,0,0,0}
 for _,r in pairs(opp) do for j=1,7 do counts[j]=counts[j]+r[j] end end
 print("COUNT "..table.concat(counts,"  "))
 print(string.format("ETA tests %d err %.1f old %.1f scored %d",X.tests,X.err,X.old,X.n))
 print(string.format("GOLD %d  L %d  N %d BF %.1f  CLIP %d",R.gold,R.why[13] or 0,R.why[14] or 0,team[3].bf or 0,team[3].clip))
end

local function observe(z,t,p,list)
 sense(t,list)
 forecast(t,list)
 local b=z.h:FindAbilityByName("antimage_blink")
 local cd=b:GetCooldownTimeRemaining()
 if H.cd and cd>H.cd+1 then
  H.actual=H.actual+1
  if F.order and t-F.order<1.5 then
   F.casts=F.casts+1
   if F.distance<=820 then F.short=F.short+1 end
   if F.goal<=820 then F.near=F.near+1 end
  end
  F.order=nil
 end
 H.cd=cd
 if H.pull then
  local a=H.pull
  local closest=9999
  local new=0
  for _,u in ipairs(list) do
   if neutral(u) then
    local d=dist(u:GetAbsOrigin(),a.p)
    if a.ids[u:entindex()] then closest=math.min(closest,d)
    elseif d<490 and not a.seen[u:entindex()] then new=new+1 end
   end
  end
  if closest<9999 then a.peak=math.max(a.peak,closest) end
  if t<=a.due then a.edge=closest a.hero=dist(p,a.p) end
  if t>=a.due and t<a.due+.6 then a.early=math.max(a.early,new) end
  if t<a.due+1.55 then
   if not a.moved then
    z.h:Stop()
    send(z,{UnitIndex=z.h:entindex(),OrderType=1,Position=a.exit,Queue=0})
    z.mode="pull" z.target=nil z.id=nil a.moved=true
   end
   return true
  end
  local old,new=0,0
  for _,u in ipairs(list) do
   if neutral(u) then
    if a.ids[u:entindex()] then old=old+1
    elseif dist(u:GetAbsOrigin(),a.p)<490 and not a.seen[u:entindex()] then new=new+1 end
   end
  end
  if old>0 and new>0 then H.ok=H.ok+1 end
  H.pulls[#H.pulls+1]=string.format("PULL %.1f %.0f %.0f old%d new%d peak%.0f at%.0f hero%.0f early%d",a.t,a.p.x,a.p.y,old,new,a.peak,a.edge,a.hero,a.early)
  H.pull=nil
  if R.active then R.active.progress=t end
 end
 local a=R.active
 local phase=t%60
 if a and a.kind=="N" and phase>=53.7 and phase<=55.7 and t<1140 and (z.lastDmg or 0)>a.t and t-z.lastDmg<.65 and dist(p,a.p)<510 and not a.pulled then
  local count,seen=0,{}
  for _,u in ipairs(list) do
   if neutral(u) then
    seen[u:entindex()]=true
    if a.units[u:entindex()] then count=count+1 end
   end
  end
  if count>0 then
   local g=living(a.nextunit) and a.nextunit:GetAbsOrigin() or p+Vector(1050,0,0)
   local exit=p+(g-p):Normalized()*1430
   local topScore=-1e8
   for i=0,15 do
    local dir=Vector(math.cos(i*math.pi/8),math.sin(i*math.pi/8),0)
    local q=p+dir*1380
    if side(z,q)>170 then
     local score=-dist(q,g)*.15+dist(q,a.p)*.35
     for j=1,6 do
      local pt=GetGroundPosition(p+dir*(j*220),nil)
      if not GridNav:IsTraversable(pt) or GridNav:IsBlocked(pt) then score=score-600 end
     end
     if score>topScore then topScore=score exit=q end
    end
   end
   if side(z,exit)<160 then exit=p+Vector(1250,450,0) end
   H.pull={peak=0,edge=0,hero=0,early=0,p=a.p,t=t,due=t-phase+60,ids=a.units,seen=seen,exit=safe(z,exit)}
   H.stack=H.stack+1 a.pulled=true
   return observe(z,t,p,list)
  end
 end
 return false
end
local function route(z,t,p,targets,ab,stay)
 H.range=ab:GetLevel()>=4 and 1100 or 960
 local horizon=math.min(60,1858-t)
 local cd=ab:GetCooldownTimeRemaining()
 local cooldown=ab:GetCooldown(math.max(0,ab:GetLevel()-1))
 local refresh=60-t%60
 local laneSeen=false
 local raw=z.h:GetAverageTrueAttackDamage(nil)
 local ok,interval=pcall(function() return z.h:GetSecondsPerAttack(false) end)
 if not ok or not interval or interval<=0 then interval=z.bf and .69 or .84 T.api=T.api+1 end
 for _,a in ipairs(targets) do
  if a.kind=="N" then
   local c
   for _,j in ipairs(H.camps) do if dist(a.p,j.p)<720 then c=j break end end
   if not c then c={p=a.p,id=#H.camps+1} H.camps[#H.camps+1]=c end
   c.seen=t c.key=a.key c.size=a.size c.kind="N"
   a.site=c.id
   local center=Vector(0,0,0)
   for _,u in ipairs(a.group) do center=center+u:GetAbsOrigin() end
   a.center=center*(1/a.size)
   predictCamp(z,a,interval,raw)
   local hit,lo,hi=0,0,0
   for _,u in ipairs(a.group) do
    if u.GetMinimumGoldBounty and u.GetMaximumGoldBounty then
     local l,h=u:GetMinimumGoldBounty(),u:GetMaximumGoldBounty()
     if l and h and h>0 then lo=lo+l hi=hi+h hit=hit+1 end
    end
   end
   if hit==a.size then a.gain=.65*(lo+hi)/2+.35*a.gain H.bounds=(H.bounds or 0)+1 end
  elseif a.kind=="L" and top(a.p) then
   laneSeen=true
   if H.front and a.units[H.front] and side(z,H.meet)>0 then
    a.p=H.meet a.eta=H.eta H.used=(H.used or 0)+1
   end
  end
  if a.kind=="L" and top(a.group[1]:GetAbsOrigin()) then deadlines(a,t) end
 end
 local opts={}
 for _,a in ipairs(targets) do opts[#opts+1]=a end
 local bf=z.bf and "B" or "P"
 if refresh<horizon then
  for _,c in ipairs(H.camps) do
   local m=R.model[bf..c.key:sub(2)] or R.model[c.key]
   local n=math.min(4,c.size)
   opts[#opts+1]={p=c.p,site=c.id,kind="N",id="R"..c.id,after=refresh,occupied=c.seen==t,sec=m.s*n,gain=m.g*n}
  end
 end
 local lm=R.model[bf.."L"]
 local eta=H.eta
 if laneSeen or H.front then eta=eta+30 end
 for i=1,2 do
  if eta<horizon and side(z,H.meet)>0 then opts[#opts+1]={p=H.meet,id="W"..i,kind="L",sec=lm.s*4,gain=lm.g*4,after=eta} end
  eta=eta+30
 end
 local function search(timed)
 local useExit=true
 local beam={{p=p,dt=0,g=0,cd=cd,used={},path="",length=0,meters=0}}
 local best
 for depth=1,16 do
  local candidates={}
  for _,v in ipairs(beam) do
   for j,a in ipairs(opts) do
    local key=a.site and ((a.after and "r" or "n")..a.site) or "a"..j
    local cleared=a.site and v.used["n"..a.site]
    if (not stay or depth>1 or a==stay or a.kind=="L") and not v.used[key] and (depth>1 or not a.after) and (not a.occupied or (cleared and cleared<refresh-1.8)) then
     local endpoint=useExit and landing(z,a,v.p) or a.p
     local d=dist(a.p,v.p)
     for style=0,1 do
      local untilReady=math.max(0,v.cd-v.dt)
      local blink=style==1
      do
       local travel=math.max(0,d-140)/335
       if blink then travel=untilReady+.35+math.max(0,d-untilReady*335-H.range-140)/335 end
       local arrival=v.dt+travel
       local start=math.max(arrival,a.after or 0)
       local duration=timed and a.newSec or a.sec
       local dt=start+duration
       local blocked=a.after and a.site and arrival<a.after and dist(v.p,a.p)<550+335*(a.after-v.dt)
       if not blocked and (start<horizon or depth==1) then
        local factor=1
        if a.dead then factor=remaining(a,start) dt=start+a.sec*math.max(.15,factor)
        elseif a.kind=="L" then factor=math.max(.1,1-math.max(0,start-(a.after or a.eta or 0)-5)/17) end
        local gain=a.gain*factor*math.max(0,math.min(1,(horizon-start)/math.max(.2,duration)))
        local g=v.g+gain
        local value=R.V[stateKey(endpoint,z.bf)] or 0
        local nv={p=endpoint,g=g,dt=dt,cd=blink and v.dt+untilReady+cooldown or v.cd,prior=v.used,key=key,
         length=depth,meters=v.meters+d,first=v.first or a,second=v.second or (depth==2 and a or nil),
         blink=(depth==1 and blink) or v.blink,travel=v.travel or travel,
         path=v.path..(blink and ">" or ".")..a.id,
         rank=(g+value*.25+75)/(dt+9),final=g+value*.25,across=v.across or a.after}
        nv.exit=v.exit or endpoint nv.estTime=v.estTime or dt
        nv.estCD=v.estCD or math.max(0,nv.cd-dt)
        candidates[#candidates+1]=nv
        if not best or nv.final>best.final then best=nv end
       end
      end
     end
    end
   end
  end
  if #candidates==0 then break end
  table.sort(candidates,function(a,b)return a.rank>b.rank end)
  beam={}
  for i=1,math.min(18,#candidates) do
   local v=candidates[i]
   if v.dt<horizon then
    v.used={}
    for k,f in pairs(v.prior) do v.used[k]=f end
    v.used[v.key]=v.dt
    beam[#beam+1]=v
   end
  end
  if #beam==0 then break end
 end
 return best
 end
 local best=search(enableTempo)
 if not best then return stay or targets[1],nil end
 if stay and best.first==stay then return stay,nil end
 best.first.exit=best.exit best.first.estTime=best.estTime best.first.estCD=best.estCD
 local a=best.first
 a.counter=H a.initial=H.actual a.planned=best.blink
 a.useBlink=best.blink a.travel=best.travel
 H.plans=H.plans+1 H.legs=H.legs+best.length H.max=math.max(H.max,best.length)
 if best.length>=4 then H.long=H.long+1 end
 if best.path:find("[>.]R") then H.revisit=H.revisit+1 end
 if best.across then H.across=H.across+1 end
 if best.blink then H.casts=H.casts+1 elseif cd<.1 then H.save=H.save+1 end
 H.routes[#H.routes+1]=string.format("PATH %.1f %.0f %.1f %s",t,best.meters,best.dt,best.path)
 return a,best.second
end
local function reportH()
 for i=1,#H.routes do print(H.routes[i]) end
 print("FORECAST "..(H.used or 0))
 if false then
  local ok=pcall(AppendToLogFile,"farm_horizon01.log",table.concat(R.rows,"\n").."\n"..table.concat(H.routes,"\n").."\n")
  print("LOG "..tostring(ok))
 end
 for _,l in ipairs(H.pulls) do print(l) end
 for k,v in pairs(R.V) do print(string.format("VALUE %s %.2f",k,v)) end
 print(string.format("PLAN n%d legs%d max%d long%d future%d respawn%d bounds%d",H.plans,H.legs,H.max,H.long,H.across,H.revisit,H.bounds or 0))
 print(string.format("BLINK plan%d actual%d save%d PULL %d/%d",H.casts,H.actual,H.save,H.ok,H.stack))
end

-- Keep tracking across target changes. Only count time spent trying to reach a unit.
local rescue={fail={},events={},timeouts=0,blocked=0}
local function avoid(a,t)
 for i=#rescue.fail,1,-1 do
  local f=rescue.fail[i]
  if f.untilT<=t then table.remove(rescue.fail,i)
  elseif a.kind==f.kind and dist(f.point,a.p)<550 then return true end
 end
 return false
end
local function failed(a,t)
 rescue.fail[#rescue.fail+1]={point=a.p,kind=a.kind,untilT=t+7}
 rescue.timeouts=rescue.timeouts+1
end
local function contact(t,p)
 local r=rescue
 if r.touch and t-r.touch<1 and dist(p,r.where)<180 then
  r.repeatUntil=t+.45
  r.repeats=(r.repeats or 0)+1
 end
 r.touch=t r.where=p
end
local function rebound(z,t,p,d)
 local r=rescue
 return r.repeatUntil and t<r.repeatUntil and dist(p,r.where)<240 and
 d>=245 and R.active and not H.pull and z.mode~="pull" and t-(z.lastDmg or 0)>=.8 and t-(r.last or 0)>1
end
local function jammed(z,t,p,d)
 local r=rescue
 if not r.anchor or dist(p,r.anchor)>105 or H.pull or z.mode=="pull" or
    t-(z.lastDmg or 0)<.8 or d<245 or not R.active then
  r.anchor=p r.at=t
  return false
 end
 return t-r.at>2.3 and t-(z.blink or 0)>.8
end
local function escape(z,t,p,goal)
 local r=rescue
 local ab=z.h:FindAbilityByName("antimage_blink")
 local blink=ab and ab:IsFullyCastable()
 local len=blink and math.min(H.range or 960,math.max(0,dist(p,goal)-135)) or 360
 local topScore,pt=-1e9,nil
 for i=0,15 do
  local u=Vector(math.cos(i*math.pi/8),math.sin(i*math.pi/8),0)
  local q=GetGroundPosition(p+u*len,nil)
  if side(z,q)>185 and GridNav:IsTraversable(q) and not GridNav:IsBlocked(q) then
   local score=-dist(q,goal)
   if not blink then
    for j=1,3 do
     local s=GetGroundPosition(p+u*(j*90),nil)
     if not GridNav:IsTraversable(s) or GridNav:IsBlocked(s) then score=score-2000 end
    end
   end
   if r.last and t-r.last<8 and dist(q,r.q)<200 then score=score-1600 end
   if score>topScore then topScore=score pt=q end
  end
 end
 if not pt then return false end
 r.events[#r.events+1]={t=t,p=p,q=pt,jump=blink,id=R.active.id,cd=ab and ab:GetCooldownTimeRemaining() or -1}
 r.at=t r.anchor=p r.last=t r.q=pt
 z.h:Stop() z.id=nil z.moving=nil z.target=nil z.lastOrder=nil
 if blink then
  z.mode="blink" z.blink=t z.blinks=(z.blinks or 0)+1 R.active.useBlink=false
  send(z,{UnitIndex=z.h:entindex(),OrderType=5,AbilityIndex=ab:entindex(),Position=pt,Queue=0})
 else
  z.mode="escape" r.wait=t+.62
  send(z,{UnitIndex=z.h:entindex(),OrderType=1,Position=pt,Queue=0})
 end
 return true
end
local function updateRescue(p,t)
 local e=rescue.events[#rescue.events]
 if e and not e.shift and t-e.t>=.6 then e.shift=dist(p,e.p) end
end
local function showRescue()
 print(string.format("FIX count %d  timeout %d  avoid %d",#rescue.events,rescue.timeouts,rescue.blocked))
 for i=math.max(1,#rescue.events-6),#rescue.events do
  local e=rescue.events[i] if e.result then print(e.result) end
  print(string.format("FIX %.1f %s %s at %.0f %.0f aim %.0f %.0f moved %.0f next %.1f",e.t,e.id,e.jump and "B" or "W",e.p.x,e.p.y,e.q.x,e.q.y,e.shift or -1,e.next or -1))
 end
end

local function choose(z,t,list,p)
 local targets={}
 local active=R.active
 local review,hasLane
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
   if k=="L" then hasLane=true end
   local birth=k=="L" and u.GetCreationTime and u:GetCreationTime() or 0
   local a
   for _,v in ipairs(targets) do
    if v.kind==k and math.abs(birth-v.birth)<5 and dist(q,v.p)<(k=="L" and 1150 or 670) then a=v break end
   end
   if not a then
    a={kind=k,p=q,x=q.x,y=q.y,birth=birth,units={},group={},size=0,d=1e9,hp=0}
    targets[#targets+1]=a
   end
   local id=u:entindex()
   a.group[#a.group+1]=u a.units[id]=true a.size=a.size+1 a.hp=a.hp+u:GetHealth()
   if dist(p,q)<a.d then a.d=dist(p,q) a.unit=u end
   if active and active.units[id] then found=a end
  end
 end
 if found then
  if found.d<active.low-75 or z.lh+z.wild>active.kills or (z.lastDmg or 0)>active.progress then
   active.progress=t active.low=found.d active.kills=z.lh+z.wild
  end
  if t-active.progress>=10 then failed(found,t) dry.retries=(dry.retries or 0)+1 end
  if t-active.progress<10 then
   active.units=found.units
   if active.kind~="N" or not active.hitAt or not hasLane or not active.review then return found end
   active.review=false review=found F.checks=F.checks+1
  end
 end
 if not review then finish(z,t) end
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
 if not review and #rescue.fail>0 then
  local alternatives={}
  for _,candidate in ipairs(targets) do
   if not avoid(candidate,t) then alternatives[#alternatives+1]=candidate end
  end
  if #alternatives>0 and #alternatives<#targets then
   rescue.blocked=rescue.blocked+1 targets=alternatives
  end
 end
 local first,second=route(z,t,p,targets,ab,review)
 if review then
  if first==review then return found end
  active.partial=true F.leave=F.leave+1 F.remain=F.remain+found.size
  first.divert=R.why[13] or 0
  finish(z,t)
  z.h:Stop() z.id=nil z.target=nil z.lastOrder=nil z.mode=nil
 end
 local explore=0
 if not second then R.single=R.single+1 end
 local roll=-1
 if R.pending then
  if living(R.pending) and first.units[R.pending:entindex()] then R.keep=R.keep+1 roll=1
  else R.changed=R.changed+1 roll=0 end
 end
 first.skip=first.d>closest+1 and 1 or 0
 R.skip=R.skip+first.skip R.n=R.n+1
 steps.rows=steps.rows or {}
 steps.rows[#steps.rows+1]=string.format("GO %.2f %s gold %d kills %d",t,first.id,R.gold,z.wild)
 first.t=t first.g=R.gold first.l=z.lh first.w=z.wild first.origin=stateKey(p,z.bf)
 first.explore=explore first.rolled=roll first.nextid=second and second.id or "-" first.nextunit=second and second.unit
 first.progress=t first.low=first.d first.kills=z.lh+z.wild
 if first.newSec then
  first.original={} first.origKills=0 first.extra=0
  for _,u in ipairs(first.group) do first.original[u:entindex()]=u end
 end
 R.active=first
 return first
end
local function result(z,t,edge)
 finish(z,t)
 for _,r in ipairs(R.rows) do print("TRAIN "..r) end
 reportH()
 local line=string.format("Z,%d,%d,%d,%d,%d,%d,%d,%d,%.1f,%d,%d,%.1f,%d,%d,%d",R.n,R.skip,R.keep,R.changed,R.single,R.gold,z.lh,z.wild,z.bf or 0,z.prev-z.start,z.passive,edge,z.clip,z.guard or 0,z.h:GetLevel())
 for k,v in pairs(R.why) do line=line..","..k.."="..v end
 print("RL "..line)
 for k,v in pairs(R.model) do print(string.format("MODEL %s %d %.3f %.3f",k,v.n,v.g,v.s)) end

end


local visits,base={},nil
local function track(z,u,kill)
 if not z or z.dir~=1 or not u or u:IsNull() then return end
 local k=u:GetTeamNumber()==4 and "N" or (lane(u) and u:GetTeamNumber()==2 and "L" or nil)
 if not k then return end
 local t,p=now(),z.h:GetAbsOrigin()
 local r=visits[#visits]
 if not r or r.k~=k or t-r.e>(k=="L" and 5 or 3) or dist(p,r.p)>(k=="L" and 1150 or 850) then
  r={k=k,s=t,p=p,n=0,b=H.actual,h=H.stack}
  visits[#visits+1]=r
 end
 r.e=t
 if kill then
  for _,e in ipairs(rescue.events) do if not e.next then e.next=t-e.t end end
  if k=="N" and R.active and R.active.units[u:entindex()] then
   R.active.matched=(R.active.matched or 0)+1
   local b=R.active
   if b.original then
    if b.original[u:entindex()]==u then
     b.origKills=b.origKills+1 b.origTime=t
    else b.extra=b.extra+1 end
   end
   R.active.lastKill=p R.active.killTime=t
   R.active.lastCD=z.h:FindAbilityByName("antimage_blink"):GetCooldownTimeRemaining()
  end
  recordGap(t)
  r.n=r.n+1 r.f=r.f or t r.l=t r.q=p r.c=H.actual
 end
end
local function showlegs()
 local line="" local prev
 for _,r in ipairs(visits) do
  if r.s>=600 and r.n>0 then
   line=line..string.format(" %s%.0f/%.0f/%.0f/%d/%.0f/%.0f/%.0f/%d/%d",r.k,r.s*10,r.f*10,r.l*10,r.n,r.p.x/10,r.p.y/10,prev and dist(prev.q,r.p) or 0,prev and r.b-prev.c or 0,r.h)
   if #line>41 then print(line) line="" end
   prev=r
  end
 end
 print(line)
 print(string.format("POST %d %d BL %d %d stack %d %d missed %d", (R.why[13] or 0)-base[1],(R.why[14] or 0)-base[2],H.casts,H.actual,H.stack,H.ok,H.missed or 0))
end


local function opportunities(u,z,t)
 if t<840 or t>=1858 or u:GetTeamNumber()~=2 or not lane(u) then return end
 local p=u:GetAbsOrigin()
 if not top(p) then return end
 local f=team[3]
 local minute=math.floor(t/60)
 local r=opp[minute] or {0,0,0,0,0,0,0}
 opp[minute]=r
 local d=dist(f.h:GetAbsOrigin(),p)
 local k=side(f,p)<0 and 1 or z==f and 2 or d<=750 and 3 or d<=2000 and 4 or 5
 r[k]=r[k]+1
 if k>=3 and R.active and R.active.kind=="N" then r[6]=r[6]+1 end
 if k>=3 and H.pull then r[7]=r[7]+1 end
end
local function hook(gm)
 gm:SetModifyGoldFilter(pay,gm)
 gm:SetDamageFilter(function(_,a)
  if not a.entindex_attacker_const or not a.entindex_victim_const then return true end
  
  local z=heroes[a.entindex_attacker_const]
  if z and started then
   local victim=EntIndexToHScript(a.entindex_victim_const)
   if z.dir==1 and z.bf and victim and victim:GetTeamNumber()==4 then
    local at=now()
    if not z.focusHit or at-z.focusHit>.15 then
     z.focusHit=at z.focusCount=(z.focusCount or 0)+1
    end
   end
   if z.dir==1 and victim and victim:GetTeamNumber()==4 and R.active and R.active.newSec and R.active.units[victim:entindex()] and a.damage>0 then
    local r=R.active
    r.hitAt=r.hitAt or now() r.review=true
    if a.entindex_inflictor_const and a.entindex_inflictor_const>0 then
     local item=EntIndexToHScript(a.entindex_inflictor_const)
     if item and not item:IsNull() and item:GetAbilityName()=="item_bfury" then r.cleave=(r.cleave or 0)+1 end
    end
   end
   track(z,victim,false)
   audit(z,victim,false)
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
  opportunities(u,z,now())
  if u:GetTeamNumber()==2 and lane(u) then calibrate(u,z,now()) end
  track(z,u,true)
  if lane(u) and (top(u:GetAbsOrigin()) or (z and z.dir==1)) then
   local r=team[5-u:GetTeamNumber()]
   if r and r.h then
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
 return FindUnitsInRadius(3,Vector(0,0,0),nil,20000,DOTA_UNIT_TARGET_TEAM_BOTH,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_NONE,FIND_ANY_ORDER,false)
end

local waves={{"npc_dota_creep_badguys_ranged",3,336,52,61,{[0]={-1974,6138,336},[1]={-1974,6138,336},[2]={-1974,6138,336},[3]={-1974,6138,336},[4]={-2103,6154,336},[5]={-2232,6171,336},[6]={-2427,6176,336},[7]={-2557,6171,336},[8]={-2751,6163,336},[9]={-2881,6158,336},[10]={-3076,6150,336},[11]={-3267,6112,336},[12]={-3393,6082,336},[13]={-3521,6057,336},[14]={-3647,6028,336},[15]={-3647,6028,336},[16]={-3647,6028,336},[17]={-3647,6028,336},[18]={-3647,6028,336},[19]={-3647,6028,336},[20]={-3647,6028,336},[21]={-3647,6028,336},[22]={-3647,6028,336},[23]={-3679,6020,336},[24]={-3679,6020,336},[25]={-3679,6020,336},[26]={-3679,6020,336},[27]={-3679,6020,336},[28]={-3679,6020,336},[29]={-3679,6020,336},[30]={-3679,6020,336},[31]={-3679,6020,336},[32]={-3679,6020,336},[33]={-3679,6020,336},[34]={-3679,6020,336},[35]={-3679,6020,336},[36]={-3679,6020,336},[37]={-3689,6017,336},[38]={-3704,5935,336},[39]={-3704,5935,336},[40]={-3704,5935,336},[41]={-3704,5935,336},[42]={-3704,5935,336},[43]={-3704,5935,336},[44]={-3704,5935,336},[45]={-3725,5930,336},[46]={-3895,5896,336},[47]={-4023,5874,336},[48]={-4023,5874,336},[49]={-4023,5874,336},[50]={-4023,5874,336},[51]={-4023,5874,336},[52]={-4066,5868,336},[53]={-4194,5849,336},[54]={-4387,5821,336},[55]={-4516,5802,336},[56]={-4709,5774,336},[57]={-4837,5755,336},[58]={-5029,5722,336},[59]={-5156,5694,336},[60]={-5347,5651,336},[61]={-5474,5623,336},[62]={-5567,5573,336},[63]={-5567,5573,336},[64]={-5567,5573,336},[65]={-5567,5573,336},[66]={-5567,5573,336},[67]={-5567,5573,336},[68]={-5567,5573,336},[69]={-5567,5573,336},[70]={-5588,5565,336},[71]={-5588,5565,336},[72]={-5588,5565,336},[73]={-5588,5565,336},[74]={-5588,5565,336},[75]={-5588,5565,336},[76]={-5588,5565,336},[77]={-5588,5565,336},[78]={-5588,5565,336},[79]={-5663,5553,336},[80]={-5823,5527,336},[81]={-5884,5458,336},[82]={-5984,5291,336},[83]={-6051,5180,336},[84]={-6084,5124,336},[85]={-6106,5018,336},[86]={-6145,4827,336},[87]={-6171,4699,336},[88]={-6197,4572,336},[89]={-6210,4508,336},[90]={-6243,4349,336},[91]={-6264,4243,336}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[0]={-2393,5998,517},[1]={-2393,5998,517},[2]={-2393,5998,517},[3]={-2393,5998,518},[4]={-2395,5924,518},[5]={-2498,5893,518},[6]={-2693,5903,518},[7]={-2823,5909,519},[8]={-3018,5918,519},[9]={-3148,5923,519},[10]={-3343,5928,519},[11]={-3537,5912,520},[12]={-3666,5902,520},[13]={-3796,5888,520},[14]={-3872,5887,520},[15]={-3918,5848,521},[16]={-4052,5801,521},[17]={-4052,5801,521},[18]={-4052,5801,521},[19]={-4052,5801,498},[20]={-4052,5801,498},[21]={-4052,5801,474},[22]={-4052,5801,474},[23]={-4052,5801,451},[24]={-4052,5801,451},[25]={-4052,5801,389},[26]={-4052,5801,389},[27]={-4052,5801,325},[28]={-4052,5801,325},[29]={-4052,5801,259},[30]={-4052,5801,259},[31]={-4052,5801,199},[32]={-4052,5801,199},[33]={-4095,5794,137},[34]={-4095,5794,115},[35]={-4095,5794,74},[36]={-4095,5794,51},[37]={-4095,5794,13},[38]={-4095,5794,13}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[0]={-2399,6135,381},[1]={-2399,6135,382},[2]={-2399,6135,343},[3]={-2399,6135,306},[4]={-2529,6134,306},[5]={-2659,6132,307},[6]={-2854,6130,307},[7]={-2984,6128,307},[8]={-3179,6125,307},[9]={-3309,6113,308},[10]={-3503,6097,308},[11]={-3693,6056,308},[12]={-3820,6027,308},[13]={-3941,5980,309},[14]={-4032,5944,309},[15]={-4032,5944,286},[16]={-4032,5944,249},[17]={-4032,5944,228},[18]={-4032,5944,162},[19]={-4032,5944,140},[20]={-4032,5944,79},[21]={-4032,5944,59},[22]={-4032,5944,38}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[0]={-2373,6068,586},[1]={-2373,6068,586},[2]={-2373,6068,586},[3]={-2373,6068,586},[4]={-2451,6070,586},[5]={-2581,6068,586},[6]={-2776,6065,586},[7]={-2906,6064,586},[8]={-3101,6062,586},[9]={-3231,6057,586},[10]={-3426,6048,586},[11]={-3555,6036,586},[12]={-3693,6008,586},[13]={-3819,5978,586},[14]={-3936,5927,586},[15]={-3961,5918,586},[16]={-4046,6014,586},[17]={-4046,6014,586},[18]={-4046,6014,586},[19]={-4046,6014,586},[20]={-4046,6014,586},[21]={-4046,6014,586},[22]={-4046,6014,586},[23]={-4046,6014,586},[24]={-4046,6014,564},[25]={-4046,6014,564},[26]={-4046,6014,545},[27]={-4046,6014,545},[28]={-4046,6014,521},[29]={-4046,6014,521},[30]={-4046,6014,498},[31]={-4046,6014,498},[32]={-4046,6014,475},[33]={-4046,6014,475},[34]={-4046,6014,452},[35]={-4046,6014,452},[36]={-4046,6014,432},[37]={-4101,5980,432},[38]={-4148,5871,433},[39]={-4148,5871,433},[40]={-4148,5871,433},[41]={-4148,5871,368},[42]={-4148,5871,369},[43]={-4148,5871,307},[44]={-4148,5871,307},[45]={-4155,5852,246},[46]={-4304,5811,248},[47]={-4412,5808,208},[48]={-4412,5808,168},[49]={-4412,5808,170},[50]={-4412,5808,132},[51]={-4412,5808,134},[52]={-4450,5801,136},[53]={-4579,5784,137},[54]={-4773,5758,139},[55]={-4901,5741,141},[56]={-5093,5704,143},[57]={-5220,5676,144},[58]={-5410,5635,146},[59]={-5537,5607,148},[60]={-5717,5568,150},[61]={-5788,5505,151},[62]={-5865,5407,153},[63]={-5888,5324,155},[64]={-5888,5324,157},[65]={-5888,5324,158},[66]={-5888,5324,137},[67]={-5888,5324,139},[68]={-5888,5324,118},[69]={-5888,5324,119},[70]={-5888,5324,121},[71]={-5888,5324,99},[72]={-5888,5324,78},[73]={-5888,5324,81},[74]={-5888,5324,82},[75]={-5888,5324,63},[76]={-5888,5324,65},[77]={-5956,5303,66},[78]={-6021,5352,68},[79]={-6062,5319,70},[80]={-6090,5248,72},[81]={-6132,5125,73},[82]={-6164,4933,75},[83]={-6185,4805,77},[84]={-6217,4612,79},[85]={-6238,4484,80},[86]={-6270,4292,82},[87]={-6288,4163,84}}},{"npc_dota_creep_badguys_ranged",3,336,52,61,{[0]={-1972,6102,336},[1]={-1972,6102,336},[2]={-1972,6102,336},[3]={-1972,6102,336},[4]={-2015,6102,336},[5]={-2026,6102,336},[6]={-2221,6103,336},[7]={-2351,6104,336},[8]={-2546,6105,336},[9]={-2676,6105,336},[10]={-2871,6106,336},[11]={-3066,6107,336},[12]={-3196,6109,336},[13]={-3320,6106,336},[14]={-3514,6086,336},[15]={-3642,6066,336},[16]={-3653,6064,336},[17]={-3653,6064,336},[18]={-3653,6064,336},[19]={-3653,6064,336},[20]={-3653,6064,336},[21]={-3653,6064,336},[22]={-3653,6064,336},[23]={-3653,6064,336},[24]={-3653,6064,336},[25]={-3653,6064,336},[26]={-3653,6064,336},[27]={-3653,6064,336},[28]={-3653,6064,336},[29]={-3653,6064,336},[30]={-3653,6064,336},[31]={-3653,6064,336},[32]={-3653,6064,336},[33]={-3653,6064,336},[34]={-3653,6064,336},[35]={-3653,6064,336},[36]={-3653,6064,336},[37]={-3708,6046,336},[38]={-3736,6030,336},[39]={-3736,6030,336},[40]={-3736,6030,336},[41]={-3736,6030,336},[42]={-3736,6030,336},[43]={-3736,6030,336},[44]={-3736,6030,336},[45]={-3736,6030,336},[46]={-3885,6003,336},[47]={-4010,5966,336},[48]={-4041,5959,336},[49]={-4041,5959,336},[50]={-4041,5959,336},[51]={-4041,5959,336},[52]={-4082,5944,336},[53]={-4205,5901,336},[54]={-4351,5861,336},[55]={-4479,5838,336},[56]={-4649,5806,336},[57]={-4649,5806,336},[58]={-4724,5792,336},[59]={-4851,5769,336},[60]={-5042,5730,336},[61]={-5169,5700,336},[62]={-5359,5656,336},[63]={-5479,5615,336},[64]={-5535,5504,336},[65]={-5535,5504,336},[66]={-5535,5504,336},[67]={-5535,5504,336},[68]={-5535,5504,336},[69]={-5535,5504,336},[70]={-5542,5496,336},[71]={-5542,5496,336},[72]={-5542,5496,336},[73]={-5542,5496,336},[74]={-5542,5496,336},[75]={-5542,5496,336},[76]={-5564,5495,336},[77]={-5564,5495,336},[78]={-5585,5494,336},[79]={-5715,5493,336},[80]={-5896,5452,336},[81]={-5986,5372,336},[82]={-6082,5213,336},[83]={-6122,5091,336},[84]={-6154,4901,336},[85]={-6177,4773,336},[86]={-6204,4624,336},[87]={-6217,4549,336},[88]={-6227,4496,336},[89]={-6240,4421,336},[90]={-6264,4293,336},[91]={-6283,4165,336}}},{"npc_dota_creep_goodguys_ranged",2,336,52,61,{[0]={-2463,6060,313},[1]={-2463,6060,156},[2]={-2463,6060,112},[3]={-2463,6060,43}}},{"npc_dota_creep_badguys_ranged",3,336,52,61,{[0]={-1966,6056,336},[1]={-1966,6056,336},[2]={-1966,6056,336},[3]={-1966,6056,336},[4]={-2094,6078,336},[5]={-2223,6100,336},[6]={-2416,6108,336},[7]={-2546,6103,336},[8]={-2741,6096,336},[9]={-2871,6091,336},[10]={-3066,6084,336},[11]={-3261,6074,336},[12]={-3325,6066,336},[13]={-3454,6050,336},[14]={-3632,5993,336},[15]={-3632,5993,336},[16]={-3632,5993,336},[17]={-3632,5993,336},[18]={-3632,5993,336},[19]={-3632,5993,336},[20]={-3632,5993,336},[21]={-3632,5993,336},[22]={-3632,5993,336},[23]={-3653,5989,336},[24]={-3664,5986,336},[25]={-3664,5986,336},[26]={-3664,5986,336},[27]={-3664,5986,336},[28]={-3664,5986,336},[29]={-3664,5986,336},[30]={-3664,5986,336},[31]={-3664,5986,336},[32]={-3664,5986,336},[33]={-3664,5986,336},[34]={-3664,5986,336},[35]={-3664,5986,336},[36]={-3664,5986,336},[37]={-3715,5970,336},[38]={-3715,5970,336},[39]={-3715,5970,336},[40]={-3715,5970,336},[41]={-3715,5970,336},[42]={-3715,5970,336},[43]={-3715,5970,336},[44]={-3715,5970,336},[45]={-3726,5967,336},[46]={-3851,5931,336},[47]={-3978,5905,336},[48]={-4027,5910,336},[49]={-4027,5910,336},[50]={-4027,5910,336},[51]={-4027,5910,336},[52]={-4037,5908,336},[53]={-4143,5885,336},[54]={-4291,5852,336},[55]={-4418,5824,336},[56]={-4608,5782,336},[57]={-4691,5765,336},[58]={-4885,5741,336},[59]={-5013,5720,336},[60]={-5203,5678,336},[61]={-5331,5651,336},[62]={-5474,5612,336},[63]={-5554,5536,336},[64]={-5554,5536,336},[65]={-5554,5536,336},[66]={-5554,5536,336},[67]={-5554,5536,336},[68]={-5554,5536,336},[69]={-5554,5536,336},[70]={-5564,5532,336},[71]={-5564,5532,336},[72]={-5564,5532,336},[73]={-5564,5532,336},[74]={-5564,5532,336},[75]={-5564,5532,336},[76]={-5574,5530,336},[77]={-5574,5530,336},[78]={-5574,5530,336},[79]={-5596,5528,336},[80]={-5790,5509,336},[81]={-5850,5495,336},[82]={-5952,5329,336},[83]={-6021,5219,336},[84]={-6038,5128,336},[85]={-6068,5060,336},[86]={-6111,4870,336},[87]={-6141,4743,336},[88]={-6170,4617,336},[89]={-6175,4596,336},[90]={-6213,4427,336},[91]={-6243,4300,336},[92]={-6268,4108,336}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[0]={-2328,5966,586},[1]={-2400,5926,586},[2]={-2456,5963,586},[3]={-2456,5963,586},[4]={-2456,5963,586},[5]={-2586,5965,586},[6]={-2781,5967,586},[7]={-2911,5968,586},[8]={-3106,5970,586},[9]={-3236,5970,586},[10]={-3431,5964,586},[11]={-3625,5951,586},[12]={-3754,5931,586},[13]={-3882,5909,586},[14]={-4019,5872,586},[15]={-4036,5871,586},[16]={-4036,5871,586},[17]={-4036,5871,563},[18]={-4036,5871,563},[19]={-4036,5871,543},[20]={-4036,5871,544},[21]={-4036,5871,520},[22]={-4036,5871,520},[23]={-4036,5871,497},[24]={-4036,5871,498},[25]={-4036,5871,477},[26]={-4036,5871,477},[27]={-4036,5871,453},[28]={-4036,5871,454},[29]={-4036,5871,433},[30]={-4036,5871,433},[31]={-4036,5871,409},[32]={-4036,5871,410},[33]={-4049,5888,410},[34]={-4063,5905,410},[35]={-4070,5914,410},[36]={-4070,5914,411},[37]={-4070,5914,411},[38]={-4078,5907,411},[39]={-4189,5931,411},[40]={-4219,5886,412},[41]={-4219,5886,412},[42]={-4219,5886,412},[43]={-4219,5886,412},[44]={-4219,5886,413},[45]={-4219,5886,413},[46]={-4240,5880,415},[47]={-4345,5851,417},[48]={-4444,5875,419},[49]={-4444,5875,420},[50]={-4444,5875,422},[51]={-4444,5875,424},[52]={-4444,5875,426},[53]={-4539,5853,427},[54]={-4687,5820,429},[55]={-4814,5792,431},[56]={-4941,5764,433},[57]={-5068,5734,434},[58]={-5257,5688,436},[59]={-5384,5658,438},[60]={-5573,5612,440},[61]={-5618,5548,441},[62]={-5761,5429,443},[63]={-5825,5370,445},[64]={-5841,5268,447},[65]={-5876,5253,447},[66]={-5876,5253,449},[67]={-5876,5253,452},[68]={-5876,5253,454},[69]={-5876,5253,454},[70]={-5876,5253,456},[71]={-5876,5253,459},[72]={-5876,5253,461},[73]={-5876,5253,461},[74]={-5876,5253,463},[75]={-5876,5253,466},[76]={-5832,5277,468},[77]={-5852,5250,469},[78]={-5888,5195,471},[79]={-5883,5294,473},[80]={-5867,5361,475},[81]={-5911,5262,476},[82]={-5986,5132,478},[83]={-6023,5093,480},[84]={-6058,4980,482},[85]={-6090,4854,483},[86]={-6138,4665,485},[87]={-6157,4592,487},[88]={-6188,4449,489},[89]={-6221,4323,490},[90]={-6260,4177,492}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[0]={-6107,5125,586},[1]={-6018,5220,586},[2]={-5856,5325,586},[3]={-5743,5388,586},[4]={-5572,5483,586},[5]={-5458,5546,586},[6]={-5274,5607,586},[7]={-5149,5642,586},[8]={-4961,5693,586},[9]={-4835,5728,586},[10]={-4645,5769,586},[11]={-4453,5804,586},[12]={-4325,5828,586},[13]={-4204,5874,586},[14]={-4124,5906,586},[15]={-4124,5906,566},[16]={-4124,5906,542},[17]={-4124,5906,445},[18]={-4124,5906,382},[19]={-4124,5906,283},[20]={-4124,5906,224},[21]={-4124,5906,124},[22]={-4124,5906,20}}},{"npc_dota_creep_goodguys_ranged",2,336,52,61,{[0]={-6224,4669,336},[1]={-6219,4799,336},[2]={-6212,4994,336},[3]={-6137,5095,336},[4]={-6004,5237,336},[5]={-5892,5303,336},[6]={-5722,5398,336},[7]={-5608,5461,336},[8]={-5438,5556,336},[9]={-5315,5596,336},[10]={-5127,5647,336},[11]={-4939,5699,336},[12]={-4813,5734,336},[13]={-4686,5761,336},[14]={-4508,5805,336},[15]={-4508,5805,336},[16]={-4508,5805,336},[17]={-4508,5805,336},[18]={-4508,5805,336},[19]={-4508,5805,336},[20]={-4508,5805,336},[21]={-4508,5805,336},[22]={-4508,5805,336},[23]={-4508,5805,336},[24]={-4508,5805,336},[25]={-4508,5805,336},[26]={-4508,5805,336},[27]={-4508,5805,336},[28]={-4508,5805,336},[29]={-4508,5805,336},[30]={-4508,5805,336},[31]={-4508,5805,336},[32]={-4508,5805,336},[33]={-4508,5805,336},[34]={-4508,5805,336},[35]={-4508,5805,336},[36]={-4508,5805,336},[37]={-4508,5805,336},[38]={-4508,5805,336},[39]={-4508,5805,336},[40]={-4508,5805,336},[41]={-4508,5805,336},[42]={-4508,5805,336},[43]={-4508,5805,336},[44]={-4508,5805,336},[45]={-4508,5805,336},[46]={-4508,5805,336},[47]={-4508,5805,336},[48]={-4508,5805,336},[49]={-4508,5805,311},[50]={-4508,5805,151},[51]={-4508,5805,126}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[0]={-6189,5038,586},[1]={-6100,5133,586},[2]={-5961,5267,586},[3]={-5847,5330,586},[4]={-5676,5425,586},[5]={-5563,5488,586},[6]={-5389,5575,586},[7]={-5264,5610,586},[8]={-5076,5662,586},[9]={-4950,5696,586},[10]={-4762,5747,586},[11]={-4570,5782,586},[12]={-4443,5806,586},[13]={-4318,5840,586},[14]={-4196,5896,586},[15]={-4197,5912,586},[16]={-4122,5979,586},[17]={-4122,5979,586},[18]={-4122,5979,566},[19]={-4122,5979,566},[20]={-4122,5979,543},[21]={-4122,5979,543},[22]={-4122,5979,520},[23]={-4122,5979,520},[24]={-4122,5979,499},[25]={-4122,5979,499},[26]={-4122,5979,438},[27]={-4122,5979,438},[28]={-4122,5979,375},[29]={-4122,5979,375},[30]={-4122,5979,312},[31]={-4122,5979,312},[32]={-4122,5979,246},[33]={-4122,5979,246},[34]={-4122,5979,183},[35]={-4122,5979,125},[36]={-4122,5979,21}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[0]={-6218,4816,586},[1]={-6213,4946,586},[2]={-6128,5109,586},[3]={-6039,5203,586},[4]={-5880,5313,586},[5]={-5767,5376,586},[6]={-5596,5470,586},[7]={-5482,5533,586},[8]={-5301,5601,586},[9]={-5176,5635,586},[10]={-4988,5687,586},[11]={-4799,5738,586},[12]={-4672,5764,586},[13]={-4544,5788,586},[14]={-4357,5841,586},[15]={-4268,5817,586},[16]={-4191,5857,586},[17]={-4172,5786,586},[18]={-4169,5783,586},[19]={-4169,5783,586},[20]={-4169,5783,586},[21]={-4169,5783,586},[22]={-4169,5783,586},[23]={-4169,5783,586},[24]={-4169,5783,586},[25]={-4169,5783,586},[26]={-4169,5783,586},[27]={-4169,5783,586},[28]={-4169,5783,586},[29]={-4169,5783,586},[30]={-4169,5783,586},[31]={-4169,5783,586},[32]={-4169,5783,586},[33]={-4169,5783,586},[34]={-4169,5783,565},[35]={-4169,5783,565},[36]={-4169,5783,543},[37]={-4169,5783,543},[38]={-4169,5783,522},[39]={-4169,5783,485},[40]={-4167,5793,384},[41]={-4167,5793,321},[42]={-4167,5793,214},[43]={-4167,5793,166},[44]={-4167,5793,89}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[0]={-6214,4938,586},[1]={-6174,5053,586},[2]={-6041,5196,586},[3]={-5942,5277,586},[4]={-5772,5372,586},[5]={-5658,5435,586},[6]={-5487,5530,586},[7]={-5369,5581,586},[8]={-5181,5632,586},[9]={-5056,5667,586},[10]={-4868,5719,586},[11]={-4678,5762,586},[12]={-4550,5786,586},[13]={-4422,5811,586},[14]={-4269,5864,586},[15]={-4194,5839,586},[16]={-4119,5835,586},[17]={-4119,5835,586},[18]={-4119,5835,566},[19]={-4119,5835,566},[20]={-4119,5835,546},[21]={-4119,5835,547},[22]={-4119,5835,524},[23]={-4119,5835,524},[24]={-4119,5835,500},[25]={-4119,5835,404},[26]={-4119,5835,383},[27]={-4119,5835,280},[28]={-4119,5835,257},[29]={-4119,5835,157},[30]={-4119,5835,138},[31]={-4119,5835,37}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[3]={3178,5729,586},[4]={3016,5735,586},[5]={2886,5740,586},[6]={2691,5746,586},[7]={2561,5749,586},[8]={2366,5755,586},[9]={2236,5759,586},[10]={2106,5763,586},[11]={1912,5773,586},[12]={1782,5781,586},[13]={1652,5787,586},[14]={1457,5795,586},[15]={1327,5800,586},[16]={1133,5809,586},[17]={1003,5814,586},[18]={808,5826,586},[19]={678,5834,586},[20]={507,5859,586},[21]={443,5871,586},[22]={252,5907,586},[23]={124,5930,586},[24]={-68,5957,586},[25]={-197,5975,586},[26]={-391,5995,586},[27]={-520,6008,586},[28]={-714,6028,586},[29]={-844,6040,586},[30]={-1038,6060,586},[31]={-1167,6073,586},[32]={-1361,6092,586},[33]={-1491,6105,586},[34]={-1685,6114,586},[35]={-1815,6114,586},[36]={-2010,6114,586},[37]={-2140,6114,586},[38]={-2335,6115,586},[39]={-2465,6114,586},[40]={-2660,6114,586},[41]={-2790,6114,586},[42]={-2985,6113,586},[43]={-3115,6113,586},[44]={-3310,6104,586},[45]={-3440,6098,586},[46]={-3632,6069,586},[47]={-3760,6045,586},[48]={-3905,6092,586},[49]={-4024,6084,586},[50]={-4209,6025,586},[51]={-4334,5991,586},[52]={-4466,6027,586},[53]={-4586,6026,586},[54]={-4712,5963,586},[55]={-4828,5905,586},[56]={-4944,5847,586},[57]={-5004,5821,586},[58]={-5190,5765,586},[59]={-5315,5727,586},[60]={-5501,5670,586},[61]={-5574,5648,586},[62]={-5715,5525,586},[63]={-5781,5481,586},[64]={-5860,5408,586},[65]={-5827,5362,586},[66]={-5811,5184,586},[67]={-5870,5110,586},[68]={-5943,5139,586},[69]={-5943,5139,586},[70]={-5943,5139,586},[71]={-5943,5139,586},[72]={-5943,5139,586},[73]={-5943,5139,586},[74]={-5943,5139,586},[75]={-5943,5139,586},[76]={-5943,5139,586},[77]={-5967,5173,586},[78]={-6013,5266,586},[79]={-6077,5153,586},[80]={-6124,4965,586},[81]={-6150,4837,586},[82]={-6187,4646,586},[83]={-6213,4519,586},[84]={-6250,4327,586},[85]={-6275,4200,586}}},{"npc_dota_creep_badguys_ranged",3,336,52,61,{[3]={3436,5896,336},[4]={3262,5898,336},[5]={3132,5900,336},[6]={2937,5902,336},[7]={2807,5903,336},[8]={2612,5905,336},[9]={2482,5906,336},[10]={2287,5908,336},[11]={2092,5910,336},[12]={1962,5911,336},[13]={1832,5912,336},[14]={1637,5913,336},[15]={1507,5913,336},[16]={1312,5914,336},[17]={1182,5915,336},[18]={987,5915,336},[19]={857,5916,336},[20]={662,5916,336},[21]={532,5916,336},[22]={337,5917,336},[23]={207,5917,336},[24]={12,5917,336},[25]={-116,5923,336},[26]={-311,5938,336},[27]={-419,5948,336},[28]={-569,5968,336},[29]={-698,5985,336},[30]={-891,6011,336},[31]={-1020,6029,336},[32]={-1213,6055,336},[33]={-1342,6072,336},[34]={-1535,6098,336},[35]={-1665,6104,336},[36]={-1860,6105,336},[37]={-1990,6106,336},[38]={-2185,6106,336},[39]={-2315,6107,336},[40]={-2510,6107,336},[41]={-2640,6108,336},[42]={-2835,6108,336},[43]={-2965,6109,336},[44]={-3160,6105,336},[45]={-3289,6097,336},[46]={-3484,6080,336},[47]={-3611,6053,336},[48]={-3760,6025,336},[49]={-3889,6012,336},[50]={-4008,6001,336},[51]={-4050,5994,336},[52]={-4093,5987,336},[53]={-4222,5967,336},[54]={-4414,5936,336},[55]={-4540,5903,336},[56]={-4727,5848,336},[57]={-4852,5812,336},[58]={-5039,5759,336},[59]={-5123,5737,336},[60]={-5291,5694,336},[61]={-5417,5662,336},[62]={-5551,5619,336},[63]={-5561,5615,336},[64]={-5594,5601,336},[65]={-5594,5601,336},[66]={-5594,5601,336},[67]={-5594,5601,336},[68]={-5594,5601,336},[69]={-5594,5601,336},[70]={-5594,5601,336},[71]={-5594,5601,336},[72]={-5594,5601,336},[73]={-5594,5601,336},[74]={-5594,5601,336},[75]={-5594,5601,336},[76]={-5594,5601,336},[77]={-5594,5601,336},[78]={-5604,5599,336},[79]={-5731,5570,336},[80]={-5854,5534,336},[81]={-5935,5433,336},[82]={-6055,5280,336},[83]={-6106,5167,336},[84]={-6147,4977,336},[85]={-6169,4849,336},[86]={-6199,4679,336},[87]={-6226,4608,336},[88]={-6265,4457,336},[89]={-6281,4328,336},[90]={-6299,4134,336}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[3]={4435,3840,586},[4]={4447,3715,586},[5]={4380,3613,586},[6]={4242,3475,586},[7]={4149,3385,586},[8]={4007,3251,586},[9]={3913,3161,586},[10]={3772,3026,586},[11]={3632,2890,586},[12]={3539,2800,586},[13]={3445,2709,586},[14]={3305,2574,586},[15]={3212,2483,586},[16]={3103,2377,586},[17]={3041,2317,586},[18]={2901,2181,586},[19]={2803,2096,586},[20]={2651,1974,586},[21]={2550,1893,586}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[3]={4451,3917,586},[4]={4290,3942,586},[5]={4182,3916,586},[6]={4071,3765,586},[7]={4014,3649,586},[8]={3927,3474,586},[9]={3850,3370,586},[10]={3727,3219,586},[11]={3603,3068,586},[12]={3520,2968,586},[13]={3436,2869,586},[14]={3312,2719,586},[15]={3228,2619,586},[16]={3104,2469,586},[17]={3048,2402,586},[18]={2965,2303,586},[19]={2881,2203,586},[20]={2748,2074,586},[21]={2647,1992,586},[22]={2497,1867,586}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[3]={3108,5813,586},[4]={2946,5811,586},[5]={2816,5810,586},[6]={2621,5807,586},[7]={2491,5806,586},[8]={2296,5804,586},[9]={2166,5803,586},[10]={1971,5801,586},[11]={1776,5800,586},[12]={1646,5799,586},[13]={1516,5799,586},[14]={1321,5798,586},[15]={1191,5797,586},[16]={996,5796,586},[17]={866,5805,586},[18]={672,5819,586},[19]={543,5835,586},[20]={352,5876,586},[21]={225,5901,586},[22]={32,5932,586},[23]={-95,5952,586},[24]={-289,5974,586},[25]={-418,5988,586},[26]={-612,6009,586},[27]={-741,6023,586},[28]={-935,6043,586},[29]={-1064,6057,586},[30]={-1258,6078,586},[31]={-1388,6092,586},[32]={-1581,6113,586},[33]={-1711,6112,586},[34]={-1906,6112,586},[35]={-2036,6113,586},[36]={-2231,6113,586},[37]={-2361,6114,586},[38]={-2556,6113,586},[39]={-2686,6113,586},[40]={-2881,6113,586},[41]={-3011,6113,586},[42]={-3206,6108,586},[43]={-3336,6103,586},[44]={-3531,6094,586},[45]={-3661,6089,586},[46]={-3851,6057,586},[47]={-3977,6024,586},[48]={-4117,5988,586},[49]={-4244,5967,586},[50]={-4438,5949,586},[51]={-4511,5902,586},[52]={-4553,5890,586},[53]={-4678,5855,586},[54]={-4866,5803,586},[55]={-4991,5768,586},[56]={-5180,5720,586},[57]={-5306,5688,586},[58]={-5495,5640,586},[59]={-5621,5608,586},[60]={-5810,5559,586},[61]={-5883,5452,586},[62]={-5932,5380,586},[63]={-5932,5380,563},[64]={-5932,5380,565},[65]={-5932,5380,478},[66]={-5932,5380,441},[67]={-5932,5380,399},[68]={-5932,5380,401},[69]={-5932,5380,315},[70]={-5948,5374,317},[71]={-5948,5374,256},[72]={-5948,5374,215},[73]={-5948,5374,192},[74]={-5948,5374,194},[75]={-5948,5374,135},[76]={-5948,5374,137},[77]={-5948,5374,114},[78]={-5949,5376,116},[79]={-5936,5355,118},[80]={-5926,5288,120},[81]={-5953,5170,121},[82]={-6033,5075,123},[83]={-6052,5001,125},[84]={-6084,4875,127},[85]={-6116,4749,128},[86]={-6165,4560,130},[87]={-6181,4497,132},[88]={-6230,4309,134},[89]={-6262,4183,135}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[3]={4352,3923,586},[4]={4191,3921,586},[5]={4107,3837,586},[6]={3999,3674,586},[7]={3927,3566,586},[8]={3812,3409,586},[9]={3733,3305,586},[10]={3614,3151,586},[11]={3495,2997,586},[12]={3415,2894,586},[13]={3336,2791,586},[14]={3216,2637,586},[15]={3137,2534,586},[16]={3017,2380,586},[17]={2938,2277,586},[18]={2818,2132,586},[19]={2718,2050,586},[20]={2567,1927,586}}},{"npc_dota_creep_badguys_ranged",3,336,52,61,{[3]={4565,4050,336},[4]={4400,3998,336},[5]={4282,3949,336},[6]={4132,3845,336},[7]={4073,3729,336},[8]={3984,3556,336},[9]={3924,3440,336},[10]={3800,3290,336},[11]={3675,3140,336},[12]={3591,3041,336},[13]={3506,2943,336},[14]={3380,2794,336},[15]={3295,2695,336},[16]={3169,2547,336},[17]={3084,2448,336},[18]={3000,2349,336},[19]={2916,2250,336},[20]={2822,2146,336},[21]={2721,2063,336},[22]={2570,1940,336},[23]={2472,1855,336}}},{"npc_dota_creep_badguys_flagbearer",3,586,37,42,{[3]={3178,5854,586},[4]={3016,5860,586},[5]={2886,5865,586},[6]={2691,5871,586},[7]={2561,5875,586},[8]={2366,5881,586},[9]={2236,5884,586},[10]={2042,5890,586},[11]={1847,5894,586},[12]={1717,5896,586},[13]={1587,5898,586},[14]={1392,5900,586},[15]={1262,5902,586},[16]={1067,5905,586},[17]={937,5906,586},[18]={742,5908,586},[19]={612,5909,586},[20]={460,5910,586},[21]={330,5911,586},[22]={135,5912,586},[23]={5,5912,586},[24]={-189,5913,586},[25]={-319,5918,586},[26]={-512,5946,586},[27]={-640,5965,586},[28]={-833,5993,586},[29]={-962,6012,586},[30]={-1155,6040,586},[31]={-1284,6058,586},[32]={-1477,6086,586},[33]={-1605,6102,586},[34]={-1800,6103,586},[35]={-1930,6104,586},[36]={-2125,6105,586},[37]={-2255,6106,586},[38]={-2450,6107,586},[39]={-2580,6107,586},[40]={-2775,6108,586},[41]={-2905,6108,586},[42]={-3100,6109,586},[43]={-3230,6104,586},[44]={-3425,6097,586},[45]={-3555,6092,586},[46]={-3747,6084,586},[47]={-3873,6052,586},[48]={-4021,6019,586},[49]={-4149,5998,586},[50]={-4342,5966,586},[51]={-4460,5952,586},[52]={-4540,5969,586},[53]={-4621,5938,586},[54]={-4783,5875,586},[55]={-4904,5828,586},[56]={-5027,5786,586},[57]={-5152,5751,586},[58]={-5340,5699,586},[59]={-5465,5664,586},[60]={-5653,5611,586},[61]={-5719,5581,586},[62]={-5815,5477,586},[63]={-5889,5463,586},[64]={-5969,5443,586},[65]={-5969,5443,586},[66]={-5969,5443,566},[67]={-5969,5443,568},[68]={-5969,5443,549},[69]={-5969,5443,550},[70]={-5969,5443,531},[71]={-5969,5443,533},[72]={-5969,5443,515},[73]={-5969,5443,516},[74]={-5969,5443,496},[75]={-5969,5443,498},[76]={-5969,5443,479},[77]={-5969,5443,480},[78]={-5980,5445,462},[79]={-6001,5426,464},[80]={-6136,5320,466},[81]={-6164,5193,467},[82]={-6192,5000,469},[83]={-6201,4936,471},[84]={-6226,4742,473},[85]={-6242,4613,474},[86]={-6268,4420,476},[87]={-6284,4291,478},[88]={-6298,4097,480}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[3]={3231,5792,586},[4]={3187,5926,586},[5]={3057,5925,586},[6]={2862,5925,586},[7]={2732,5924,586},[8]={2537,5924,586},[9]={2407,5923,586},[10]={2212,5923,586},[11]={2017,5922,586},[12]={1887,5922,586},[13]={1757,5922,586},[14]={1562,5921,586},[15]={1432,5921,586},[16]={1237,5921,586},[17]={1107,5921,586},[18]={912,5921,586},[19]={782,5921,586},[20]={590,5934,586},[21]={472,5982,586},[22]={278,5974,586},[23]={202,5975,586},[24]={7,5976,586},[25]={-122,5978,586},[26]={-317,5993,586},[27]={-446,6003,586},[28]={-640,6022,586},[29]={-770,6035,586},[30]={-964,6054,586},[31]={-1093,6067,586},[32]={-1287,6086,586},[33]={-1416,6099,586},[34]={-1611,6114,586},[35]={-1741,6114,586},[36]={-1936,6114,586},[37]={-2066,6114,586},[38]={-2261,6115,586},[39]={-2391,6115,586},[40]={-2586,6114,586},[41]={-2716,6114,586},[42]={-2911,6114,586},[43]={-3041,6114,586},[44]={-3236,6108,586},[45]={-3365,6102,586},[46]={-3559,6082,586},[47]={-3687,6059,586},[48]={-3815,6037,586},[49]={-3944,6025,586},[50]={-4138,5999,586},[51]={-4202,5990,586},[52]={-4373,6021,586},[53]={-4453,6097,586},[54]={-4625,6018,586},[55]={-4741,5958,586},[56]={-4856,5898,586},[57]={-4923,5864,586},[58]={-5104,5794,586},[59]={-5229,5755,586},[60]={-5415,5698,586},[61]={-5488,5676,586},[62]={-5608,5614,586},[63]={-5663,5501,586},[64]={-5760,5348,586},[65]={-5804,5244,586},[66]={-5883,5181,586},[67]={-5883,5181,586},[68]={-5883,5181,586},[69]={-5883,5181,586},[70]={-5883,5181,586},[71]={-5883,5181,586},[72]={-5883,5181,586},[73]={-5883,5181,586},[74]={-5883,5181,586},[75]={-5883,5181,586},[76]={-5897,5198,586},[77]={-5924,5232,586},[78]={-5938,5248,586},[79]={-5986,5288,586},[80]={-6014,5241,586},[81]={-6059,5167,586},[82]={-6102,5046,586},[83]={-6128,4919,586},[84]={-6153,4791,586},[85]={-6179,4664,586},[86]={-6218,4473,586},[87]={-6231,4409,586},[88]={-6270,4218,586},[89]={-6278,4089,586}}},{"npc_dota_creep_badguys_flagbearer",3,586,37,42,{[3]={4475,3760,586},[4]={4382,3614,586},[5]={4290,3522,586},[6]={4149,3387,586},[7]={4055,3298,586},[8]={3914,3163,586},[9]={3820,3073,586},[10]={3680,2937,586},[11]={3540,2802,586},[12]={3447,2711,586},[13]={3353,2621,586},[14]={3213,2485,586},[15]={3120,2394,586},[16]={2980,2258,586},[17]={2887,2168,586},[18]={2737,2043,586},[19]={2636,1962,586}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[54]={-6242,4180,586},[55]={-6237,4310,586},[56]={-6230,4505,586},[57]={-6225,4635,586},[58]={-6217,4830,586},[59]={-6213,4960,586},[60]={-6115,5117,586},[61]={-6040,5223,586},[62]={-5985,5304,586},[63]={-5985,5304,564},[64]={-5985,5304,502},[65]={-5985,5304,482},[66]={-5985,5304,341},[67]={-5985,5304,243},[68]={-5985,5304,141},[69]={-5985,5304,81}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[54]={-6248,4079,586},[55]={-6243,4209,586},[56]={-6235,4404,586},[57]={-6230,4534,586},[58]={-6223,4729,586},[59]={-6217,4859,586},[60]={-6189,5045,586},[61]={-6107,5146,586},[62]={-6041,5252,586},[63]={-6042,5348,586},[64]={-6028,5362,586},[65]={-6028,5362,562},[66]={-6028,5362,564},[67]={-6028,5362,541},[68]={-6028,5362,543},[69]={-6028,5362,545},[70]={-6028,5362,523},[71]={-6028,5362,500},[72]={-6028,5362,478},[73]={-6028,5362,480},[74]={-6028,5362,435},[75]={-6028,5362,412},[76]={-6028,5362,297}}},{"npc_dota_creep_goodguys_flagbearer",2,586,37,42,{[55]={-6246,4095,586},[56]={-6238,4290,586},[57]={-6233,4420,586},[58]={-6226,4615,586},[59]={-6221,4745,586},[60]={-6214,4940,586},[61]={-6176,5057,586},[62]={-6083,5189,586},[63]={-6057,5236,586},[64]={-6100,5356,586},[65]={-6044,5434,586},[66]={-6044,5434,586},[67]={-6044,5434,586},[68]={-6044,5434,586},[69]={-6044,5434,586},[70]={-6044,5434,586},[71]={-6044,5434,586},[72]={-6044,5434,548},[73]={-6044,5434,512},[74]={-6044,5434,475},[75]={-6044,5434,440},[76]={-6044,5434,311},[77]={-6044,5434,176}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[56]={-6242,4169,586},[57]={-6238,4299,586},[58]={-6230,4494,586},[59]={-6225,4624,586},[60]={-6218,4819,586},[61]={-6213,4949,586},[62]={-6106,5102,586},[63]={-6070,5150,586},[64]={-5980,5230,586},[65]={-5950,5239,586},[66]={-5950,5239,565},[67]={-5950,5239,543},[68]={-5950,5239,521},[69]={-5950,5239,500},[70]={-5950,5239,456},[71]={-5950,5239,434},[72]={-5950,5239,334},[73]={-5950,5239,272},[74]={-5950,5239,206},[75]={-5950,5239,108}}},{"npc_dota_creep_goodguys_ranged",2,336,52,61,{[57]={-6243,4137,336},[58]={-6236,4331,336},[59]={-6231,4461,336},[60]={-6224,4656,336},[61]={-6219,4786,336},[62]={-6164,4946,336},[63]={-6164,4946,336},[64]={-6164,4946,336},[65]={-6164,4946,336},[66]={-6164,4946,336},[67]={-6164,4946,336},[68]={-6164,4946,336},[69]={-6164,4946,336},[70]={-6164,4946,336},[71]={-6164,4946,336},[72]={-6164,4946,336},[73]={-6164,4946,336}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[63]={3189,5755,586},[64]={3028,5723,586},[65]={2898,5729,586},[66]={2703,5736,586},[67]={2573,5740,586},[68]={2378,5747,586},[69]={2248,5751,586},[70]={2054,5758,586},[71]={1924,5758,586},[72]={1729,5754,586},[73]={1599,5752,586},[74]={1404,5749,586},[75]={1274,5747,586},[76]={1079,5744,586},[77]={949,5745,586},[78]={754,5758,586},[79]={625,5767,586},[80]={435,5815,586},[81]={309,5846,586},[82]={119,5885,586},[83]={-8,5908,586},[84]={-201,5939,586},[85]={-330,5955,586},[86]={-524,5978,586},[87]={-653,5994,586},[88]={-846,6018,586},[89]={-975,6034,586},[90]={-1169,6057,586},[91]={-1298,6073,586},[92]={-1491,6097,586},[93]={-1621,6108,586},[94]={-1816,6108,586},[95]={-1946,6108,586},[96]={-2141,6109,586},[97]={-2271,6109,586},[98]={-2466,6109,586},[99]={-2596,6109,586},[100]={-2791,6110,586},[101]={-2921,6110,586},[102]={-3116,6109,586},[103]={-3245,6100,586},[104]={-3440,6086,586},[105]={-3568,6066,586},[106]={-3759,6025,586},[107]={-3886,5998,586},[108]={-4076,5955,586},[109]={-4203,5927,586},[110]={-4393,5885,586},[111]={-4520,5857,586},[112]={-4711,5815,586},[113]={-4838,5786,586},[114]={-5028,5743,586},[115]={-5154,5713,586},[116]={-5344,5667,586},[117]={-5470,5637,586},[118]={-5660,5591,586},[119]={-5849,5545,586},[120]={-5909,5431,586}}},{"npc_dota_creep_badguys_ranged",3,336,52,61,{[63]={3436,5896,336},[64]={3274,5908,336},[65]={3144,5918,336},[66]={2954,5918,336},[67]={2824,5918,336},[68]={2629,5919,336},[69]={2499,5919,336},[70]={2304,5919,336},[71]={2174,5919,336},[72]={1979,5919,336},[73]={1849,5919,336},[74]={1654,5919,336},[75]={1524,5919,336},[76]={1329,5919,336},[77]={1199,5919,336},[78]={1004,5919,336},[79]={874,5919,336},[80]={679,5919,336},[81]={549,5919,336},[82]={354,5919,336},[83]={235,5919,336},[84]={73,5938,336},[85]={-12,5947,336},[86]={-207,5958,336},[87]={-336,5966,336},[88]={-530,5986,336},[89]={-659,6001,336},[90]={-853,6024,336},[91]={-982,6039,336},[92]={-1176,6062,336},[93]={-1305,6077,336},[94]={-1499,6100,336},[95]={-1628,6109,336},[96]={-1823,6109,336},[97]={-1953,6109,336},[98]={-2148,6109,336},[99]={-2278,6110,336},[100]={-2473,6110,336},[101]={-2603,6110,336},[102]={-2798,6110,336},[103]={-2928,6110,336},[104]={-3123,6110,336},[105]={-3253,6100,336},[106]={-3447,6086,336},[107]={-3575,6064,336},[108]={-3766,6024,336},[109]={-3893,5996,336},[110]={-4083,5954,336},[111]={-4210,5926,336},[112]={-4401,5883,336},[113]={-4528,5855,336},[114]={-4718,5813,336},[115]={-4845,5785,336},[116]={-5035,5741,336},[117]={-5161,5711,336},[118]={-5351,5665,336},[119]={-5540,5620,336},[120]={-5667,5589,336}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[63]={4352,3923,586},[64]={4212,3933,586},[65]={4120,3856,586},[66]={4013,3693,586},[67]={3940,3585,586},[68]={3826,3428,586},[69]={3747,3324,586},[70]={3628,3170,586},[71]={3549,3067,586},[72]={3429,2913,586},[73]={3350,2810,586},[74]={3230,2656,586},[75]={3151,2553,586},[76]={3051,2424,586},[77]={2998,2356,586},[78]={2898,2227,586},[79]={2865,2185,586},[80]={2744,2072,586},[81]={2661,2003,586},[82]={2528,1892,586}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[63]={4451,3917,586},[64]={4454,3776,586},[65]={4429,3664,586},[66]={4300,3517,586},[67]={4214,3420,586},[68]={4082,3276,586},[69]={3986,3189,586},[70]={3843,3056,586},[71]={3748,2968,586},[72]={3606,2834,586},[73]={3511,2745,586},[74]={3369,2612,586},[75]={3274,2523,586},[76]={3132,2390,586},[77]={3078,2327,586},[78]={2988,2182,586},[79]={2882,2105,586},[80]={2719,1999,586},[81]={2610,1928,586}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[63]={3126,5864,586},[64]={2974,5864,586},[65]={2876,5863,586},[66]={2681,5862,586},[67]={2551,5862,586},[68]={2356,5861,586},[69]={2226,5860,586},[70]={2031,5860,586},[71]={1901,5859,586},[72]={1706,5859,586},[73]={1576,5858,586},[74]={1381,5858,586},[75]={1251,5858,586},[76]={1056,5857,586},[77]={926,5860,586},[78]={732,5867,586},[79]={634,5873,586},[80]={464,5904,586},[81]={336,5927,586},[82]={143,5956,586},[83]={68,5962,586},[84]={-126,5972,586},[85]={-202,5978,586},[86]={-396,5994,586},[87]={-526,6006,586},[88]={-720,6026,586},[89]={-849,6039,586},[90]={-1043,6059,586},[91]={-1172,6072,586},[92]={-1366,6092,586},[93]={-1496,6105,586},[94]={-1690,6114,586},[95]={-1820,6113,586},[96]={-2015,6113,586},[97]={-2145,6113,586},[98]={-2340,6113,586},[99]={-2470,6113,586},[100]={-2665,6113,586},[101]={-2795,6113,586},[102]={-2990,6112,586},[103]={-3120,6112,586},[104]={-3315,6097,586},[105]={-3444,6087,586},[106]={-3635,6050,586},[107]={-3762,6023,586},[108]={-3953,5981,586},[109]={-4080,5953,586},[110]={-4270,5911,586},[111]={-4397,5883,586},[112]={-4588,5841,586},[113]={-4715,5813,586},[114]={-4905,5771,586},[115]={-5032,5742,586},[116]={-5221,5696,586},[117]={-5348,5666,586},[118]={-5537,5620,586},[119]={-5727,5575,586},[120]={-5853,5544,586}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[63]={4290,3973,586},[64]={4145,3890,586},[65]={4074,3784,586},[66]={3962,3624,586},[67]={3886,3518,586},[68]={3769,3362,586},[69]={3690,3259,586},[70]={3571,3104,586},[71]={3492,3001,586},[72]={3374,2847,586},[73]={3294,2743,586},[74]={3176,2589,586},[75]={3096,2486,586},[76]={2978,2331,586},[77]={2899,2228,586},[78]={2772,2095,586},[79]={2672,2012,586},[80]={2522,1888,586}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[63]={4435,3840,586},[64]={4426,3662,586},[65]={4339,3577,586},[66]={4200,3440,586},[67]={4108,3348,586},[68]={3969,3211,586},[69]={3875,3121,586},[70]={3734,2987,586},[71]={3641,2896,586},[72]={3501,2761,586},[73]={3407,2670,586},[74]={3267,2535,586},[75]={3174,2444,586},[76]={3065,2339,586},[77]={2995,2271,586},[78]={2870,2151,586},[79]={2769,2069,586},[80]={2617,1947,586},[81]={2516,1864,586}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[63]={3126,5792,586},[64]={2952,5792,586},[65]={2822,5792,586},[66]={2627,5792,586},[67]={2497,5792,586},[68]={2302,5792,586},[69]={2172,5792,586},[70]={1977,5792,586},[71]={1847,5792,586},[72]={1652,5792,586},[73]={1522,5792,586},[74]={1327,5792,586},[75]={1197,5792,586},[76]={1002,5792,586},[77]={872,5800,586},[78]={678,5815,586},[79]={549,5832,586},[80]={359,5872,586},[81]={231,5899,586},[82]={39,5929,586},[83]={-88,5950,586},[84]={-282,5972,586},[85]={-412,5986,586},[86]={-605,6007,586},[87]={-735,6021,586},[88]={-928,6042,586},[89]={-1058,6056,586},[90]={-1252,6077,586},[91]={-1381,6090,586},[92]={-1575,6111,586},[93]={-1705,6111,586},[94]={-1900,6111,586},[95]={-2030,6111,586},[96]={-2225,6111,586},[97]={-2355,6111,586},[98]={-2550,6111,586},[99]={-2680,6111,586},[100]={-2875,6111,586},[101]={-3005,6111,586},[102]={-3199,6105,586},[103]={-3329,6095,586},[104]={-3523,6077,586},[105]={-3650,6049,586},[106]={-3841,6008,586},[107]={-3968,5980,586},[108]={-4158,5938,586},[109]={-4285,5910,586},[110]={-4475,5867,586},[111]={-4602,5839,586},[112]={-4792,5797,586},[113]={-4919,5769,586},[114]={-5109,5724,586},[115]={-5235,5693,586},[116]={-5425,5647,586},[117]={-5551,5617,586},[118]={-5741,5571,586},[119]={-5894,5477,586},[120]={-5939,5359,586}}},{"npc_dota_creep_badguys_ranged",3,336,52,61,{[63]={4565,4050,336},[64]={4493,3869,336},[65]={4445,3748,336},[66]={4344,3593,336},[67]={4259,3494,336},[68]={4133,3346,336},[69]={4040,3254,336},[70]={3897,3121,336},[71]={3803,3032,336},[72]={3661,2898,336},[73]={3567,2809,336},[74]={3426,2674,336},[75]={3331,2585,336},[76]={3190,2451,336},[77]={3119,2383,336},[78]={2986,2257,336},[79]={2943,2208,336},[80]={2815,2076,336},[81]={2738,2016,336},[82]={2602,1909,336}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[63]={3189,5828,586},[64]={3048,5835,586},[65]={2983,5836,586},[66]={2788,5838,586},[67]={2658,5840,586},[68]={2463,5842,586},[69]={2333,5843,586},[70]={2138,5845,586},[71]={2008,5846,586},[72]={1813,5847,586},[73]={1683,5848,586},[74]={1488,5849,586},[75]={1358,5849,586},[76]={1163,5850,586},[77]={1033,5851,586},[78]={838,5857,586},[79]={708,5862,586},[80]={558,5885,586},[81]={430,5905,586},[82]={237,5934,586},[83]={173,5942,586},[84]={-21,5954,586},[85]={-108,5961,586},[86]={-302,5978,586},[87]={-431,5989,586},[88]={-625,6010,586},[89]={-754,6024,586},[90]={-948,6045,586},[91]={-1078,6058,586},[92]={-1272,6079,586},[93]={-1401,6093,586},[94]={-1595,6113,586},[95]={-1725,6113,586},[96]={-1920,6112,586},[97]={-2050,6112,586},[98]={-2245,6112,586},[99]={-2375,6112,586},[100]={-2570,6112,586},[101]={-2700,6112,586},[102]={-2895,6112,586},[103]={-3025,6112,586},[104]={-3219,6104,586},[105]={-3349,6094,586},[106]={-3542,6072,586},[107]={-3670,6045,586},[108]={-3860,6004,586},[109]={-3987,5976,586},[110]={-4177,5933,586},[111]={-4304,5905,586},[112]={-4495,5863,586},[113]={-4622,5835,586},[114]={-4812,5792,586},[115]={-4939,5764,586},[116]={-5128,5719,586},[117]={-5255,5688,586},[118]={-5444,5643,586},[119]={-5634,5597,586},[120]={-5760,5567,586}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[118]={-6212,4070,586},[119]={-6210,4265,586},[120]={-6209,4395,586},[121]={-6208,4525,586},[122]={-6206,4720,586},[123]={-6204,4850,586},[124]={-6181,5036,586},[125]={-6093,5132,586},[126]={-5953,5266,586},[127]={-5840,5329,586},[128]={-5670,5425,586},[129]={-5557,5489,586},[130]={-5383,5577,586},[131]={-5258,5611,586},[132]={-5070,5663,586},[133]={-4945,5698,586},[134]={-4757,5748,586},[135]={-4629,5772,586},[136]={-4437,5807,586},[137]={-4309,5831,586},[138]={-4117,5866,586},[139]={-3989,5886,586},[140]={-3796,5912,586},[141]={-3667,5929,586},[142]={-3474,5955,586},[143]={-3345,5973,586},[144]={-3151,5999,586},[145]={-3022,6013,586},[146]={-2828,6028,586},[147]={-2698,6038,586},[148]={-2504,6053,586},[149]={-2374,6063,586},[150]={-2180,6078,586},[151]={-2050,6079,586},[152]={-1855,6086,586},[153]={-1779,6091,586},[154]={-1779,6091,563},[155]={-1779,6091,523},[156]={-1779,6091,440},[157]={-1779,6091,440},[158]={-1779,6091,353},[159]={-1779,6091,353},[160]={-1779,6091,268},[161]={-1779,6091,236},[162]={-1779,6091,153},[163]={-1779,6091,153},[164]={-1779,6091,72},[165]={-1779,6091,72},[166]={-1779,6091,10}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[119]={-6238,4180,480},[120]={-6234,4310,480},[121]={-6229,4440,481},[122]={-6223,4635,481},[123]={-6218,4765,481},[124]={-6211,4960,481},[125]={-6158,5070,482},[126]={-6025,5212,482},[127]={-5920,5286,482},[128]={-5750,5381,482},[129]={-5636,5445,483},[130]={-5466,5540,483},[131]={-5346,5587,483},[132]={-5158,5639,483},[133]={-5032,5673,484},[134]={-4844,5725,484},[135]={-4718,5755,484},[136]={-4526,5790,484},[137]={-4399,5814,485},[138]={-4207,5849,485},[139]={-4079,5873,485},[140]={-3886,5900,485},[141]={-3757,5917,486},[142]={-3564,5943,486},[143]={-3435,5961,486},[144]={-3242,5987,486},[145]={-3113,6004,487},[146]={-2919,6021,487},[147]={-2789,6031,487},[148]={-2595,6046,487},[149]={-2465,6056,488},[150]={-2271,6071,488},[151]={-2141,6080,488},[152]={-1946,6084,488},[153]={-1845,6122,489},[154]={-1754,6158,489},[155]={-1754,6158,489},[156]={-1754,6158,489},[157]={-1754,6158,489},[158]={-1754,6158,490},[159]={-1754,6158,490},[160]={-1754,6158,490},[161]={-1754,6158,490},[162]={-1754,6158,491},[163]={-1754,6158,491},[164]={-1754,6158,491},[165]={-1754,6158,491},[166]={-1754,6158,492},[167]={-1759,6218,492},[168]={-1769,6126,492},[169]={-1768,6107,492},[170]={-1768,6107,493},[171]={-1768,6107,493},[172]={-1768,6107,493},[173]={-1768,6107,493},[174]={-1768,6107,494},[175]={-1768,6107,494},[176]={-1768,6107,494},[177]={-1768,6107,494},[178]={-1768,6107,471},[179]={-1768,6107,430},[180]={-1768,6107,430},[181]={-1768,6107,386},[182]={-1768,6107,386},[183]={-1768,6107,345},[184]={-1768,6107,251}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[119]={-6223,4059,549},[120]={-6221,4189,549},[121]={-6218,4319,549},[122]={-6215,4514,549},[123]={-6212,4644,550},[124]={-6208,4839,550},[125]={-6206,4969,550},[126]={-6103,5124,550},[127]={-6015,5220,551},[128]={-5851,5323,551},[129]={-5738,5387,551},[130]={-5568,5482,551},[131]={-5454,5546,552},[132]={-5270,5608,552},[133]={-5145,5642,552},[134]={-4957,5694,552},[135]={-4832,5728,553},[136]={-4641,5769,553},[137]={-4513,5793,553},[138]={-4322,5828,553},[139]={-4194,5852,554},[140]={-4001,5884,554},[141]={-3873,5901,554},[142]={-3679,5927,554},[143]={-3551,5945,555},[144]={-3357,5971,555},[145]={-3229,5988,555},[146]={-3035,6012,555},[147]={-2905,6022,556},[148]={-2711,6037,556},[149]={-2581,6047,556},[150]={-2387,6062,556},[151]={-2257,6072,557},[152]={-2063,6084,557},[153]={-1914,6099,557},[154]={-1860,6109,557},[155]={-1810,6205,558},[156]={-1711,6216,558},[157]={-1690,6193,558},[158]={-1690,6193,558},[159]={-1690,6193,559},[160]={-1690,6193,559},[161]={-1690,6193,559},[162]={-1690,6193,559},[163]={-1690,6193,560},[164]={-1690,6193,560},[165]={-1690,6193,560},[166]={-1690,6193,560},[167]={-1691,6166,561},[168]={-1697,6123,561},[169]={-1697,6123,561},[170]={-1697,6123,561},[171]={-1697,6123,562},[172]={-1697,6123,562},[173]={-1697,6123,520},[174]={-1697,6123,520},[175]={-1697,6123,521},[176]={-1697,6123,521},[177]={-1697,6123,500},[178]={-1697,6123,459},[179]={-1697,6123,362},[180]={-1697,6123,362},[181]={-1697,6123,303},[182]={-1697,6123,303},[183]={-1697,6123,243},[184]={-1697,6123,243}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[120]={-6231,4077,586},[121]={-6227,4207,586},[122]={-6222,4402,586},[123]={-6219,4532,586},[124]={-6214,4727,586},[125]={-6211,4856,586},[126]={-6185,5043,586},[127]={-6096,5138,586},[128]={-5954,5270,586},[129]={-5841,5333,586},[130]={-5670,5427,586},[131]={-5557,5491,586},[132]={-5383,5578,586},[133]={-5258,5613,586},[134]={-5070,5664,586},[135]={-4945,5698,586},[136]={-4756,5749,586},[137]={-4628,5772,586},[138]={-4437,5808,586},[139]={-4309,5831,586},[140]={-4117,5866,586},[141]={-3988,5886,586},[142]={-3795,5912,586},[143]={-3666,5929,586},[144]={-3473,5955,586},[145]={-3344,5973,586},[146]={-3151,5999,586},[147]={-3022,6013,586},[148]={-2827,6028,586},[149]={-2698,6038,586},[150]={-2503,6053,586},[151]={-2374,6063,586},[152]={-2179,6078,586},[153]={-2006,6086,586},[154]={-1917,6049,586},[155]={-1799,6021,586},[156]={-1788,6018,586},[157]={-1788,6018,566},[158]={-1788,6018,566},[159]={-1788,6018,523},[160]={-1788,6018,524},[161]={-1788,6018,480},[162]={-1788,6018,480},[163]={-1788,6018,440},[164]={-1788,6018,441},[165]={-1788,6018,397},[166]={-1788,6018,397},[167]={-1788,6018,351},[168]={-1788,6018,332},[169]={-1788,6018,290},[170]={-1788,6018,223},[171]={-1788,6018,138},[172]={-1788,6018,117},[173]={-1788,6018,79},[174]={-1788,6018,13}}},{"npc_dota_creep_goodguys_ranged",2,336,52,61,{[122]={-6244,4233,336},[123]={-6239,4363,336},[124]={-6231,4558,336},[125]={-6225,4688,336},[126]={-6217,4883,336},[127]={-6212,5013,336},[128]={-6079,5155,336},[129]={-5990,5250,336},[130]={-5820,5345,336},[131]={-5706,5408,336},[132]={-5536,5503,336},[133]={-5422,5566,336},[134]={-5235,5620,336},[135]={-5109,5654,336},[136]={-4921,5705,336},[137]={-4796,5739,336},[138]={-4604,5776,336},[139]={-4477,5800,336},[140]={-4285,5835,336},[141]={-4157,5859,336},[142]={-3964,5889,336},[143]={-3836,5906,336},[144]={-3642,5933,336},[145]={-3514,5950,336},[146]={-3320,5976,336},[147]={-3191,5993,336},[148]={-2998,6015,336},[149]={-2868,6025,336},[150]={-2674,6040,336},[151]={-2544,6050,336},[152]={-2350,6065,336},[153]={-2177,6075,336},[154]={-2177,6075,336},[155]={-2177,6075,336},[156]={-2177,6075,336},[157]={-2177,6075,336},[158]={-2177,6075,336},[159]={-2177,6075,336},[160]={-2177,6075,336},[161]={-2177,6075,336},[162]={-2177,6075,336},[163]={-2177,6075,336},[164]={-2177,6075,336},[165]={-2177,6075,336},[166]={-2177,6075,336},[167]={-2177,6075,336},[168]={-2177,6075,336},[169]={-2177,6075,336},[170]={-2177,6075,336},[171]={-2177,6075,336},[172]={-2177,6075,336},[173]={-2177,6075,336},[174]={-2177,6075,336},[175]={-2177,6075,336},[176]={-2177,6075,336},[177]={-2177,6075,336},[178]={-2177,6075,336},[179]={-2177,6075,336},[180]={-2177,6075,336},[181]={-2177,6075,336},[182]={-2177,6075,336},[183]={-2177,6075,336},[184]={-2177,6075,230},[185]={-2177,6075,125},[186]={-2177,6075,126},[187]={-2177,6075,127}}},{"npc_dota_badguys_siege",3,935,59,72,{[123]={4424,3881,935},[124]={4456,3762,935},[125]={4419,3643,935},[126]={4276,3511,935},[127]={4184,3419,935},[128]={4046,3281,935},[129]={3952,3192,935},[130]={3811,3057,935},[131]={3717,2967,935},[132]={3576,2832,935},[133]={3483,2741,935},[134]={3343,2606,935},[135]={3249,2516,935},[136]={3109,2380,935},[137]={3046,2320,935},[138]={2978,2209,935},[139]={2909,2145,935},[140]={2773,2038,935},[141]={2670,1959,935},[142]={2517,1837,935}}},{"npc_dota_creep_badguys_ranged",3,336,52,61,{[123]={3411,5861,336},[124]={3233,5812,336},[125]={3104,5813,336},[126]={2909,5818,336},[127]={2779,5821,336},[128]={2585,5825,336},[129]={2455,5828,336},[130]={2260,5832,336},[131]={2130,5834,336},[132]={1935,5837,336},[133]={1805,5839,336},[134]={1610,5841,336},[135]={1480,5842,336},[136]={1285,5844,336},[137]={1155,5845,336},[138]={960,5848,336},[139]={873,5852,336},[140]={700,5865,336},[141]={571,5875,336},[142]={442,5892,336},[143]={312,5894,336},[144]={117,5897,336},[145]={-12,5899,336},[146]={-207,5901,336},[147]={-336,5916,336},[148]={-529,5944,336},[149]={-657,5964,336},[150]={-797,5984,336},[151]={-925,6003,336},[152]={-1075,6025,336},[153]={-1248,6032,336},[154]={-1292,6033,336},[155]={-1292,6033,336},[156]={-1292,6033,336},[157]={-1292,6033,336},[158]={-1292,6033,336},[159]={-1292,6033,336},[160]={-1292,6033,336},[161]={-1292,6033,336},[162]={-1292,6033,336},[163]={-1292,6033,336},[164]={-1292,6033,336},[165]={-1292,6033,336},[166]={-1292,6033,336},[167]={-1313,6035,336},[168]={-1313,6035,336},[169]={-1313,6035,336},[170]={-1313,6035,336},[171]={-1313,6035,336},[172]={-1313,6035,336},[173]={-1313,6035,336},[174]={-1313,6035,336},[175]={-1313,6035,336},[176]={-1313,6035,336},[177]={-1313,6035,336},[178]={-1313,6035,336},[179]={-1313,6035,336},[180]={-1313,6035,336},[181]={-1313,6035,336},[182]={-1313,6035,336},[183]={-1313,6035,336},[184]={-1313,6035,336},[185]={-1335,6039,336},[186]={-1507,6058,336},[187]={-1636,6069,336},[188]={-1754,6077,336},[189]={-1884,6075,336},[190]={-2079,6072,336},[191]={-2209,6070,336},[192]={-2404,6067,336},[193]={-2534,6066,336},[194]={-2729,6063,336},[195]={-2859,6062,336},[196]={-3054,6059,336},[197]={-3129,6050,336},[198]={-3129,6050,336},[199]={-3129,6050,336},[200]={-3129,6050,336},[201]={-3129,6050,336},[202]={-3129,6050,336},[203]={-3129,6050,336},[204]={-3129,6050,336},[205]={-3129,6050,336},[206]={-3129,6050,336},[207]={-3129,6050,336},[208]={-3129,6050,336},[209]={-3129,6050,336},[210]={-3129,6050,336},[211]={-3129,6050,336},[212]={-3129,6050,336},[213]={-3129,6050,336},[214]={-3129,6050,336},[215]={-3129,6050,336},[216]={-3129,6050,313},[217]={-3129,6050,314},[218]={-3129,6050,242},[219]={-3129,6050,196},[220]={-3129,6050,45},[221]={-3129,6050,47}}},{"npc_dota_badguys_siege",3,935,59,72,{[123]={3168,5792,935},[124]={3085,5674,935},[125]={2956,5688,935},[126]={2761,5707,935},[127]={2632,5719,935},[128]={2438,5736,935},[129]={2308,5747,935},[130]={2114,5764,935},[131]={1984,5774,935},[132]={1789,5776,935},[133]={1659,5777,935},[134]={1464,5779,935},[135]={1334,5780,935},[136]={1139,5782,935},[137]={1009,5783,935},[138]={815,5797,935},[139]={685,5807,935},[140]={494,5843,935},[141]={388,5866,935},[142]={239,5894,935},[143]={112,5919,935},[144]={-80,5949,935},[145]={-209,5967,935},[146]={-365,6040,935},[147]={-495,6049,935},[148]={-689,6063,935},[149]={-819,6072,935},[150]={-949,6080,935},[151]={-1078,6089,935},[152]={-1208,6093,935},[153]={-1230,6093,935},[154]={-1230,6093,935},[155]={-1230,6093,935},[156]={-1230,6093,935},[157]={-1230,6093,935},[158]={-1230,6093,935},[159]={-1230,6093,935},[160]={-1230,6093,935},[161]={-1230,6093,935},[162]={-1230,6093,935},[163]={-1230,6093,935},[164]={-1230,6093,935},[165]={-1230,6093,935},[166]={-1230,6093,935},[167]={-1230,6093,935},[168]={-1230,6093,935},[169]={-1230,6093,935},[170]={-1230,6093,935},[171]={-1230,6093,935},[172]={-1230,6093,935},[173]={-1230,6093,935},[174]={-1230,6093,935},[175]={-1230,6093,935},[176]={-1230,6093,935},[177]={-1230,6093,935},[178]={-1230,6093,935},[179]={-1230,6093,935},[180]={-1230,6093,935},[181]={-1230,6093,935},[182]={-1230,6093,935},[183]={-1230,6093,935},[184]={-1230,6093,935},[185]={-1230,6093,935},[186]={-1230,6093,935},[187]={-1251,6095,935},[188]={-1424,6108,935},[189]={-1554,6119,935},[190]={-1749,6119,935},[191]={-1879,6119,935},[192]={-2074,6118,935},[193]={-2204,6117,935},[194]={-2399,6117,935},[195]={-2529,6116,935},[196]={-2724,6116,935},[197]={-2853,6107,935},[198]={-2939,6094,935},[199]={-2939,6094,935},[200]={-2939,6094,935},[201]={-2939,6094,935},[202]={-2939,6094,935},[203]={-2939,6094,935},[204]={-2939,6094,935},[205]={-2939,6094,935},[206]={-2939,6094,935},[207]={-2939,6094,935},[208]={-2939,6094,935},[209]={-2939,6094,935},[210]={-2939,6094,935},[211]={-2939,6094,935},[212]={-2939,6094,935},[213]={-2939,6094,935},[214]={-2939,6094,935},[215]={-2939,6094,935},[216]={-2939,6094,935},[217]={-2939,6094,935},[218]={-2939,6094,935},[219]={-2939,6094,935},[220]={-2939,6094,935},[221]={-2939,6094,935},[222]={-2939,6094,935},[223]={-2939,6094,935},[224]={-2939,6094,935},[225]={-2939,6094,935},[226]={-2939,6094,935},[227]={-2939,6094,935},[228]={-2939,6094,935},[229]={-2939,6094,935},[230]={-2939,6094,935},[231]={-2939,6094,935},[232]={-2939,6094,935},[233]={-2939,6094,935},[234]={-2939,6094,935},[235]={-2939,6094,935},[236]={-2939,6094,935},[237]={-2939,6094,935},[238]={-2939,6094,935},[239]={-2939,6094,935}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[123]={3209,5864,586},[124]={3037,5876,586},[125]={2907,5885,586},[126]={2712,5896,586},[127]={2582,5903,586},[128]={2388,5913,586},[129]={2258,5920,586},[130]={2063,5930,586},[131]={1933,5933,586},[132]={1738,5931,586},[133]={1608,5930,586},[134]={1413,5929,586},[135]={1283,5928,586},[136]={1088,5927,586},[137]={958,5926,586},[138]={763,5925,586},[139]={633,5925,586},[140]={438,5924,586},[141]={308,5924,586},[142]={131,5945,586},[143]={1,5943,586},[144]={-192,5947,586},[145]={-322,5960,586},[146]={-462,5976,586},[147]={-591,5991,586},[148]={-784,6014,586},[149]={-913,6029,586},[150]={-1064,6047,586},[151]={-1193,6063,586},[152]={-1387,6083,586},[153]={-1516,6077,586},[154]={-1601,6059,586},[155]={-1630,6040,586},[156]={-1658,5977,586},[157]={-1686,5905,586},[158]={-1797,5921,586},[159]={-1797,5921,586},[160]={-1797,5921,586},[161]={-1797,5921,586},[162]={-1797,5921,586},[163]={-1797,5921,586},[164]={-1797,5921,586},[165]={-1797,5921,586},[166]={-1797,5921,586},[167]={-1797,5921,586},[168]={-1797,5921,545},[169]={-1797,5921,545},[170]={-1797,5921,502},[171]={-1797,5921,503},[172]={-1797,5921,465},[173]={-1797,5921,465},[174]={-1797,5921,427},[175]={-1802,5936,428},[176]={-1792,6021,428},[177]={-1792,6021,385},[178]={-1792,6021,348},[179]={-1792,6021,349},[180]={-1792,6021,310},[181]={-1792,6021,310},[182]={-1792,6021,269},[183]={-1792,6021,270},[184]={-1792,6021,229},[185]={-1792,6021,229},[186]={-1824,6025,192},[187]={-1932,6040,193},[188]={-2067,6003,155},[189]={-2175,6002,155},[190]={-2370,6000,155},[191]={-2489,5999,156},[192]={-2641,5997,156},[193]={-2771,5996,156},[194]={-2966,5995,156},[195]={-3096,5994,157},[196]={-3291,5986,157},[197]={-3388,5982,157},[198]={-3469,5902,157},[199]={-3579,5899,158},[200]={-3579,5899,158},[201]={-3579,5899,158},[202]={-3579,5899,116},[203]={-3579,5899,117},[204]={-3579,5899,59},[205]={-3579,5899,59}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[123]={3251,5792,586},[124]={3133,5800,586},[125]={3003,5810,586},[126]={2808,5823,586},[127]={2679,5830,586},[128]={2484,5841,586},[129]={2354,5848,586},[130]={2159,5858,586},[131]={2030,5866,586},[132]={1835,5866,586},[133]={1705,5865,586},[134]={1510,5864,586},[135]={1380,5863,586},[136]={1185,5862,586},[137]={1055,5861,586},[138]={860,5865,586},[139]={795,5870,586},[140]={601,5891,586},[141]={483,5903,586},[142]={363,5904,586},[143]={233,5905,586},[144]={38,5908,586},[145]={-90,5914,586},[146]={-285,5923,586},[147]={-414,5941,586},[148]={-607,5968,586},[149]={-736,5986,586},[150]={-886,6007,586},[151]={-1015,6024,586},[152]={-1143,6035,586},[153]={-1326,6019,586},[154]={-1455,6004,586},[155]={-1646,5965,586},[156]={-1734,5959,586},[157]={-1734,5959,586},[158]={-1734,5959,586},[159]={-1734,5959,586},[160]={-1734,5959,586},[161]={-1734,5959,586},[162]={-1734,5959,586},[163]={-1734,5959,586},[164]={-1734,5959,586},[165]={-1734,5959,586},[166]={-1734,5959,586},[167]={-1734,5959,586},[168]={-1734,5959,586},[169]={-1734,5959,586},[170]={-1734,5959,586},[171]={-1734,5959,586},[172]={-1734,5959,586},[173]={-1734,5959,586},[174]={-1734,5959,586},[175]={-1734,5959,586},[176]={-1776,5949,586},[177]={-1839,5965,586},[178]={-1860,6047,586},[179]={-1860,6047,586},[180]={-1860,6047,586},[181]={-1860,6047,586},[182]={-1860,6047,586},[183]={-1860,6047,586},[184]={-1860,6047,586},[185]={-1860,6047,586},[186]={-2032,6062,586},[187]={-2086,6067,586},[188]={-2141,6064,586},[189]={-2271,6063,586},[190]={-2466,6061,586},[191]={-2553,6060,586},[192]={-2726,6059,586},[193]={-2856,6058,586},[194]={-3051,6057,586},[195]={-3181,6056,586},[196]={-3373,6028,586},[197]={-3458,6010,586},[198]={-3530,5953,586},[199]={-3530,5953,586},[200]={-3530,5953,586},[201]={-3530,5953,562},[202]={-3530,5953,540},[203]={-3530,5953,521},[204]={-3530,5953,474},[205]={-3530,5953,454},[206]={-3530,5953,409},[207]={-3530,5953,387},[208]={-3530,5953,284},[209]={-3530,5953,262},[210]={-3530,5953,156},[211]={-3530,5953,136},[212]={-3530,5953,2}}},{"npc_dota_creep_badguys_flagbearer",3,586,37,42,{[123]={3095,5833,586},[124]={2921,5836,586},[125]={2791,5837,586},[126]={2596,5839,586},[127]={2466,5841,586},[128]={2271,5843,586},[129]={2141,5844,586},[130]={1946,5846,586},[131]={1816,5847,586},[132]={1622,5848,586},[133]={1491,5848,586},[134]={1296,5849,586},[135]={1167,5850,586},[136]={972,5851,586},[137]={842,5856,586},[138]={647,5864,586},[139]={519,5886,586},[140]={327,5921,586},[141]={198,5941,586},[142]={5,5969,586},[143]={-123,5985,586},[144]={-316,6007,586},[145]={-446,6021,586},[146]={-640,6037,586},[147]={-769,6048,586},[148]={-964,6065,586},[149]={-1093,6076,586},[150]={-1287,6093,586},[151]={-1417,6104,586},[152]={-1612,6101,586},[153]={-1687,6096,586},[154]={-1687,6096,562},[155]={-1687,6096,523},[156]={-1687,6096,479},[157]={-1687,6096,480},[158]={-1687,6096,379},[159]={-1687,6096,381},[160]={-1687,6096,271},[161]={-1687,6096,272},[162]={-1687,6096,175},[163]={-1687,6096,177},[164]={-1687,6096,69},[165]={-1687,6096,70}}},{"npc_dota_creep_badguys_ranged",3,336,52,61,{[123]={4561,4040,336},[124]={4489,3859,336},[125]={4441,3738,336},[126]={4332,3580,336},[127]={4248,3481,336},[128]={4121,3333,336},[129]={4028,3243,336},[130]={3885,3110,336},[131]={3790,3021,336},[132]={3649,2887,336},[133]={3555,2797,336},[134]={3413,2663,336},[135]={3319,2573,336},[136]={3178,2439,336},[137]={3099,2364,336},[138]={3028,2297,336},[139]={3028,2297,336},[140]={2934,2208,336},[141]={2838,2120,336},[142]={2686,1999,336},[143]={2584,1917,336}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[123]={4301,3955,586},[124]={4153,3975,586},[125]={4086,3863,586},[126]={3982,3698,586},[127]={3913,3588,586},[128]={3800,3429,586},[129]={3722,3325,586},[130]={3606,3169,586},[131]={3528,3065,586},[132]={3410,2909,586},[133]={3332,2805,586},[134]={3215,2649,586},[135]={3137,2545,586},[136]={3020,2389,586},[137]={2942,2286,586},[138]={2889,2216,586},[139]={2811,2127,586},[140]={2660,2004,586},[141]={2560,1921,586}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[123]={3095,5750,586},[124]={2921,5747,586},[125]={2791,5746,586},[126]={2596,5744,586},[127]={2466,5742,586},[128]={2271,5740,586},[129]={2141,5739,586},[130]={1946,5737,586},[131]={1816,5736,586},[132]={1622,5735,586},[133]={1491,5735,586},[134]={1296,5734,586},[135]={1167,5733,586},[136]={972,5733,586},[137]={842,5743,586},[138]={647,5757,586},[139]={521,5789,586},[140]={333,5838,586},[141]={206,5866,586},[142]={55,5880,586},[143]={-74,5889,586},[144]={-268,5906,586},[145]={-396,5925,586},[146]={-589,5954,586},[147]={-718,5973,586},[148]={-911,6001,586},[149]={-997,6014,586},[150]={-1168,6040,586},[151]={-1297,6059,586},[152]={-1490,6077,586},[153]={-1628,6054,586},[154]={-1711,6028,586},[155]={-1711,6028,586},[156]={-1711,6028,586},[157]={-1711,6028,567},[158]={-1711,6028,568},[159]={-1711,6028,547},[160]={-1711,6028,548},[161]={-1711,6028,526},[162]={-1711,6028,527},[163]={-1711,6028,508},[164]={-1711,6028,509},[165]={-1711,6028,491},[166]={-1711,6028,492},[167]={-1711,6028,470},[168]={-1711,6028,471},[169]={-1711,6028,427},[170]={-1711,6028,404},[171]={-1711,6028,362},[172]={-1711,6028,343},[173]={-1711,6028,297},[174]={-1711,6028,277},[175]={-1708,6049,237},[176]={-1708,6049,216},[177]={-1708,6049,192},[178]={-1708,6049,192},[179]={-1708,6049,148},[180]={-1708,6049,129},[181]={-1708,6049,108},[182]={-1708,6049,108},[183]={-1708,6049,64},[184]={-1708,6049,42},[185]={-1725,6062,42},[186]={-1889,6092,42},[187]={-2013,6114,42},[188]={-2170,6136,43},[189]={-2300,6134,43},[190]={-2495,6131,43},[191]={-2625,6130,43},[192]={-2820,6127,44},[193]={-2950,6125,44},[194]={-3144,6121,44},[195]={-3274,6110,44},[196]={-3459,6053,45},[197]={-3529,6025,45},[198]={-3529,6025,23}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[123]={4448,3808,586},[124]={4410,3639,586},[125]={4313,3553,586},[126]={4171,3419,586},[127]={4077,3329,586},[128]={3937,3194,586},[129]={3843,3103,586},[130]={3703,2967,586},[131]={3610,2876,586},[132]={3471,2740,586},[133]={3378,2649,586},[134]={3239,2513,586},[135]={3146,2422,586},[136]={3006,2286,586},[137]={2913,2195,586},[138]={2817,2108,586},[139]={2715,2027,586},[140]={2563,1905,586}}},{"npc_dota_creep_badguys_melee",3,586,37,42,{[123]={4382,3962,586},[124]={4212,3933,586},[125]={4174,3911,586},[126]={4072,3789,586},[127]={3997,3683,586},[128]={3883,3524,586},[129]={3807,3419,586},[130]={3690,3263,586},[131]={3611,3159,586},[132]={3493,3005,586},[133]={3414,2901,586},[134]={3295,2746,586},[135]={3216,2643,586},[136]={3098,2488,586},[137]={3032,2402,586},[138]={2975,2311,586},[139]={2978,2221,586},[140]={2863,2122,586},[141]={2761,2042,586},[142]={2608,1922,586},[143]={2507,1840,586}}},{"npc_dota_creep_badguys_flagbearer",3,586,37,42,{[123]={4216,3938,586},[124]={4091,3814,586},[125]={4016,3708,586},[126]={3903,3549,586},[127]={3827,3443,586},[128]={3710,3288,586},[129]={3631,3185,586},[130]={3512,3030,586},[131]={3433,2926,586},[132]={3315,2772,586},[133]={3236,2668,586},[134]={3117,2513,586},[135]={3038,2410,586},[136]={2920,2255,586},[137]={2840,2154,586},[138]={2698,2034,586},[139]={2597,1951,586}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[174]={-6246,4073,586},[175]={-6241,4203,586},[176]={-6234,4398,586},[177]={-6229,4528,586},[178]={-6221,4723,586},[179]={-6217,4853,586},[180]={-6188,5039,586},[181]={-6100,5134,586},[182]={-5958,5266,586},[183]={-5845,5329,586},[184]={-5674,5424,586},[185]={-5561,5488,586},[186]={-5388,5575,586},[187]={-5262,5610,586},[188]={-5074,5662,586},[189]={-4949,5696,586},[190]={-4761,5747,586},[191]={-4633,5771,586},[192]={-4441,5806,586},[193]={-4313,5830,586},[194]={-4122,5865,586},[195]={-3993,5885,586},[196]={-3804,5927,586},[197]={-3692,5968,586},[198]={-3617,6062,586},[199]={-3607,6061,586},[200]={-3563,6046,586},[201]={-3563,6046,586},[202]={-3563,6046,586},[203]={-3563,6046,586},[204]={-3563,6046,586},[205]={-3563,6046,586},[206]={-3563,6046,586},[207]={-3563,6046,586},[208]={-3563,6046,586},[209]={-3563,6046,586},[210]={-3563,6046,586},[211]={-3563,6046,586},[212]={-3563,6046,586},[213]={-3563,6046,586},[214]={-3542,6046,586},[215]={-3412,6047,586},[216]={-3237,6118,586},[217]={-3200,6118,586},[218]={-3200,6118,586},[219]={-3200,6118,586},[220]={-3200,6118,586},[221]={-3200,6118,586},[222]={-3200,6118,586},[223]={-3179,6122,586},[224]={-3179,6122,519},[225]={-3179,6122,521},[226]={-3179,6122,454},[227]={-3179,6122,430},[228]={-3179,6122,389},[229]={-3179,6122,391},[230]={-3179,6122,329},[231]={-3179,6122,305},[232]={-3179,6122,264},[233]={-3179,6122,266},[234]={-3202,6127,202},[235]={-3246,6203,203},[236]={-3199,6263,158},[237]={-3199,6263,161},[238]={-3199,6263,163},[239]={-3199,6263,164}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[174]={-6242,4197,586},[175]={-6237,4327,586},[176]={-6230,4522,586},[177]={-6225,4652,586},[178]={-6217,4847,586},[179]={-6212,4977,586},[180]={-6106,5130,586},[181]={-6017,5225,586},[182]={-5853,5327,586},[183]={-5739,5390,586},[184]={-5568,5485,586},[185]={-5455,5548,586},[186]={-5271,5609,586},[187]={-5145,5643,586},[188]={-4957,5695,586},[189]={-4832,5729,586},[190]={-4641,5770,586},[191]={-4513,5793,586},[192]={-4322,5829,586},[193]={-4194,5852,586},[194]={-4001,5884,586},[195]={-3873,5901,586},[196]={-3688,5961,586},[197]={-3618,5989,586},[198]={-3618,5989,562},[199]={-3618,5989,521},[200]={-3598,5981,477},[201]={-3598,5981,446},[202]={-3598,5981,362},[203]={-3598,5981,363},[204]={-3598,5981,285},[205]={-3598,5981,287},[206]={-3598,5981,194},[207]={-3598,5981,195},[208]={-3598,5981,134},[209]={-3598,5981,98},[210]={-3598,5981,75},[211]={-3598,5981,38}}},{"npc_dota_creep_goodguys_flagbearer",2,586,37,42,{[176]={-6245,4118,586},[177]={-6240,4248,586},[178]={-6232,4443,586},[179]={-6227,4573,586},[180]={-6220,4768,586},[181]={-6215,4898,586},[182]={-6159,5072,586},[183]={-6070,5167,586},[184]={-5920,5288,586},[185]={-5806,5351,586},[186]={-5636,5446,586},[187]={-5522,5509,586},[188]={-5345,5587,586},[189]={-5220,5622,586},[190]={-5032,5674,586},[191]={-4907,5708,586},[192]={-4717,5755,586},[193]={-4590,5779,586},[194]={-4398,5814,586},[195]={-4270,5838,586},[196]={-4078,5873,586},[197]={-3952,5900,586},[198]={-3779,5976,586},[199]={-3730,6031,586},[200]={-3706,6174,586},[201]={-3693,6099,586},[202]={-3651,5931,586},[203]={-3651,5931,586},[204]={-3651,5931,586},[205]={-3651,5931,586},[206]={-3643,5924,586},[207]={-3630,5917,586},[208]={-3630,5917,586},[209]={-3630,5917,586},[210]={-3630,5917,586},[211]={-3630,5917,586},[212]={-3630,5917,586},[213]={-3630,5917,586},[214]={-3463,5961,586},[215]={-3337,5990,586},[216]={-3195,5979,586},[217]={-3195,5979,586},[218]={-3195,5979,586},[219]={-3195,5979,586},[220]={-3195,5979,586},[221]={-3195,5979,586},[222]={-3190,5989,586},[223]={-3152,6054,586},[224]={-3152,6054,562},[225]={-3152,6054,563},[226]={-3152,6054,540},[227]={-3152,6054,542},[228]={-3152,6054,544},[229]={-3152,6054,521},[230]={-3152,6054,500},[231]={-3152,6054,502},[232]={-3152,6054,504},[233]={-3152,6054,482},[234]={-3152,6054,463},[235]={-3131,6060,465},[236]={-3131,6060,467},[237]={-3131,6060,446},[238]={-3131,6060,407},[239]={-3131,6060,388}}},{"npc_dota_creep_goodguys_melee",2,586,37,42,{[176]={-6240,4227,586},[177]={-6235,4357,586},[178]={-6228,4552,586},[179]={-6223,4682,586},[180]={-6216,4877,586},[181]={-6211,5007,586},[182]={-6084,5152,586},[183]={-5995,5247,586},[184]={-5825,5341,586},[185]={-5711,5405,586},[186]={-5541,5499,586},[187]={-5427,5563,586},[188]={-5240,5617,586},[189]={-5115,5651,586},[190]={-4927,5703,586},[191]={-4801,5737,586},[192]={-4610,5775,586},[193]={-4482,5799,586},[194]={-4291,5834,586},[195]={-4163,5858,586},[196]={-3970,5888,586},[197]={-3849,5933,586},[198]={-3692,6030,586},[199]={-3666,6116,586},[200]={-3568,6121,586},[201]={-3620,6093,586},[202]={-3560,6118,586},[203]={-3492,6053,586},[204]={-3490,6042,586},[205]={-3490,6042,586},[206]={-3490,6042,586},[207]={-3490,6042,586},[208]={-3490,6042,586},[209]={-3490,6042,586},[210]={-3490,6042,586},[211]={-3490,6042,586},[212]={-3490,6042,586},[213]={-3490,6042,586},[214]={-3317,6046,586},[215]={-3220,6048,550},[216]={-3220,6048,552},[217]={-3220,6048,511},[218]={-3220,6048,481},[219]={-3220,6048,441},[220]={-3220,6048,443},[221]={-3220,6048,406},[222]={-3248,6063,408},[223]={-3272,6126,410},[224]={-3175,6194,371},[225]={-3175,6194,372},[226]={-3175,6194,349},[227]={-3175,6194,328},[228]={-3175,6194,307},[229]={-3175,6194,287},[230]={-3175,6194,226},[231]={-3175,6194,207},[232]={-3175,6194,188},[233]={-3175,6194,167},[234]={-3175,6194,144},[235]={-3175,6194,99},[236]={-3175,6194,66},[237]={-3175,6194,21},[238]={-3175,6194,22}}},{"npc_dota_creep_goodguys_ranged",2,336,52,61,{[177]={-6244,4148,336},[178]={-6237,4342,336},[179]={-6232,4472,336},[180]={-6224,4667,336},[181]={-6219,4797,336},[182]={-6212,4992,336},[183]={-6137,5093,336},[184]={-6004,5235,336},[185]={-5895,5304,336},[186]={-5724,5398,336},[187]={-5610,5461,336},[188]={-5440,5556,336},[189]={-5316,5595,336},[190]={-5128,5647,336},[191]={-5003,5682,336},[192]={-4815,5733,336},[193]={-4688,5761,336},[194]={-4496,5796,336},[195]={-4368,5820,336},[196]={-4177,5855,336},[197]={-4050,5884,336},[198]={-4009,5897,336},[199]={-4009,5897,336},[200]={-4009,5897,336},[201]={-4009,5897,336},[202]={-4009,5897,336},[203]={-4009,5897,336},[204]={-4009,5897,336},[205]={-4009,5897,336},[206]={-4009,5897,336},[207]={-4009,5897,336},[208]={-4009,5897,336},[209]={-4009,5897,336},[210]={-4009,5897,336},[211]={-4009,5897,336},[212]={-4009,5897,336},[213]={-3987,5900,336},[214]={-3838,5926,336},[215]={-3710,5949,336},[216]={-3613,5959,336},[217]={-3613,5959,336},[218]={-3613,5959,336},[219]={-3613,5959,336},[220]={-3613,5959,336},[221]={-3613,5959,336},[222]={-3575,5979,336},[223]={-3575,5979,336},[224]={-3575,5979,336},[225]={-3575,5979,336},[226]={-3575,5979,336},[227]={-3575,5979,336},[228]={-3575,5979,336},[229]={-3575,5979,336},[230]={-3575,5979,336},[231]={-3575,5979,336},[232]={-3575,5979,336},[233]={-3575,5979,336},[234]={-3564,5982,336},[235]={-3533,5992,336},[236]={-3533,5992,336},[237]={-3533,5992,336},[238]={-3533,5992,336},[239]={-3533,5992,336}}},{"npc_dota_goodguys_siege",2,935,59,72,{[178]={-6241,4231,935},[179]={-6236,4360,935},[180]={-6228,4555,935},[181]={-6223,4685,935},[182]={-6216,4880,935},[183]={-6211,5010,935},[184]={-6084,5155,935},[185]={-5995,5249,935},[186]={-5824,5343,935},[187]={-5710,5406,935},[188]={-5540,5501,935},[189]={-5426,5564,935},[190]={-5239,5618,935},[191]={-5113,5652,935},[192]={-4925,5704,935},[193]={-4800,5738,935},[194]={-4609,5776,935},[195]={-4481,5799,935},[196]={-4289,5835,935},[197]={-4195,5858,935},[198]={-4195,5858,935},[199]={-4195,5858,935},[200]={-4195,5858,935},[201]={-4195,5858,935},[202]={-4195,5858,935},[203]={-4195,5858,935},[204]={-4195,5858,935},[205]={-4195,5858,935},[206]={-4195,5858,935},[207]={-4195,5858,935},[208]={-4195,5858,935},[209]={-4195,5858,935},[210]={-4195,5858,935},[211]={-4195,5858,935},[212]={-4195,5858,935},[213]={-4195,5858,935},[214]={-4141,5867,935},[215]={-4013,5885,935},[216]={-3819,5903,935},[217]={-3797,5902,935},[218]={-3797,5902,935},[219]={-3797,5902,935},[220]={-3797,5902,935},[221]={-3797,5902,935},[222]={-3753,5934,935},[223]={-3753,5934,935},[224]={-3753,5934,935},[225]={-3753,5934,935},[226]={-3753,5934,935},[227]={-3753,5934,935},[228]={-3753,5934,935},[229]={-3753,5934,935},[230]={-3753,5934,935},[231]={-3753,5934,935},[232]={-3753,5934,935},[233]={-3753,5934,935},[234]={-3709,5930,935},[235]={-3709,5930,935},[236]={-3709,5930,935},[237]={-3709,5930,935},[238]={-3709,5930,935},[239]={-3709,5930,935}}},{"npc_dota_creep_badguys_melee",3,598,38,43,{[183]={3136,5846,598},[184]={2974,5853,598},[185]={2844,5859,598},[186]={2649,5866,598},[187]={2519,5870,598},[188]={2324,5877,598},[189]={2194,5881,598},[190]={1999,5887,598},[191]={1869,5885,598},[192]={1674,5881,598},[193]={1544,5879,598},[194]={1349,5876,598},[195]={1219,5874,598},[196]={1024,5871,598},[197]={894,5873,598},[198]={700,5878,598},[199]={614,5892,598},[200]={422,5926,598},[201]={294,5947,598},[202]={100,5972,598},[203]={-28,5988,598},[204]={-222,6009,598},[205]={-351,6023,598},[206]={-502,6035,598},[207]={-632,6045,598},[208]={-826,6060,598},[209]={-956,6071,598},[210]={-1150,6086,598},[211]={-1280,6096,598},[212]={-1474,6112,598},[213]={-1604,6121,598},[214]={-1798,6129,598},[215]={-1928,6134,598},[216]={-2123,6141,598},[217]={-2253,6146,598},[218]={-2448,6155,598},[219]={-2578,6162,598},[220]={-2773,6168,598},[221]={-2859,6170,598},[222]={-3029,6153,598},[223]={-3053,6086,598},[224]={-3060,6079,598},[225]={-3060,6079,598},[226]={-3060,6079,598},[227]={-3060,6079,598},[228]={-3060,6079,598},[229]={-3060,6079,598},[230]={-3060,6079,598},[231]={-3060,6079,598},[232]={-3060,6079,598},[233]={-3060,6079,598},[234]={-3060,6079,598},[235]={-3060,6079,598},[236]={-3060,6079,577},[237]={-3060,6079,538},[238]={-3060,6079,481},[239]={-3060,6079,444}}},{"npc_dota_creep_badguys_melee",3,598,38,43,{[183]={4435,3840,598},[184]={4447,3715,598},[185]={4380,3613,598},[186]={4242,3475,598},[187]={4149,3384,598},[188]={4008,3250,598},[189]={3913,3160,598},[190]={3773,3025,598},[191]={3680,2934,598},[192]={3540,2799,598},[193]={3446,2708,598},[194]={3306,2573,598},[195]={3213,2482,598},[196]={3104,2377,598},[197]={3010,2287,598},[198]={2917,2196,598},[199]={2821,2109,598},[200]={2672,1983,598},[201]={2573,1899,598}}},{"npc_dota_creep_badguys_melee",3,598,38,43,{[183]={4451,3917,598},[184]={4454,3798,598},[185]={4442,3696,598},[186]={4314,3555,598},[187]={4218,3467,598},[188]={4077,3332,598},[189]={3984,3242,598},[190]={3843,3106,598},[191]={3750,3016,598},[192]={3611,2879,598},[193]={3518,2789,598},[194]={3379,2652,598},[195]={3286,2561,598},[196]={3170,2447,598},[197]={3100,2379,598},[198]={3007,2288,598},[199]={2914,2197,598},[200]={2769,2067,598},[201]={2670,1983,598},[202]={2521,1857,598}}},{"npc_dota_creep_badguys_melee",3,598,38,43,{[183]={3216,5832,598},[184]={3108,5842,598},[185]={2978,5853,598},[186]={2784,5869,598},[187]={2654,5877,598},[188]={2460,5890,598},[189]={2330,5899,598},[190]={2135,5912,598},[191]={2006,5920,598},[192]={1811,5920,598},[193]={1681,5920,598},[194]={1486,5920,598},[195]={1356,5920,598},[196]={1161,5920,598},[197]={1031,5920,598},[198]={836,5920,598},[199]={706,5920,598},[200]={511,5920,598},[201]={435,5920,598},[202]={240,5920,598},[203]={110,5920,598},[204]={-41,5924,598},[205]={-171,5929,598},[206]={-365,5944,598},[207]={-494,5961,598},[208]={-687,5987,598},[209]={-816,6004,598},[210]={-945,6021,598},[211]={-1074,6038,598},[212]={-1267,6063,598},[213]={-1396,6081,598},[214]={-1589,6105,598},[215]={-1719,6112,598},[216]={-1914,6121,598},[217]={-2044,6128,598},[218]={-2238,6137,598},[219]={-2368,6145,598},[220]={-2563,6156,598},[221]={-2681,6181,598},[222]={-2788,6145,598},[223]={-2861,6167,598},[224]={-3020,6197,598},[225]={-3055,6272,598},[226]={-3125,6275,598},[227]={-3125,6275,598},[228]={-3125,6275,598},[229]={-3125,6275,598},[230]={-3125,6275,598},[231]={-3125,6275,598},[232]={-3125,6275,598},[233]={-3125,6275,598},[234]={-3125,6275,598},[235]={-3125,6275,598},[236]={-3125,6275,598},[237]={-3125,6275,576},[238]={-3125,6275,577},[239]={-3125,6275,559}}},{"npc_dota_creep_badguys_melee",3,598,38,43,{[183]={4352,3923,598},[184]={4191,3921,598},[185]={4107,3837,598},[186]={4000,3674,598},[187]={3928,3566,598},[188]={3815,3406,598},[189]={3736,3304,598},[190]={3616,3150,598},[191]={3536,3047,598},[192]={3416,2893,598},[193]={3337,2791,598},[194]={3217,2637,598},[195]={3137,2534,598},[196]={3018,2380,598},[197]={2938,2277,598},[198]={2817,2131,598},[199]={2717,2048,598},[200]={2567,1922,598}}},{"npc_dota_creep_badguys_melee",3,598,38,43,{[183]={3108,5770,598},[184]={2946,5772,598},[185]={2816,5773,598},[186]={2621,5776,598},[187]={2491,5777,598},[188]={2296,5779,598},[189]={2166,5780,598},[190]={1971,5782,598},[191]={1841,5783,598},[192]={1646,5784,598},[193]={1516,5784,598},[194]={1321,5785,598},[195]={1191,5786,598},[196]={996,5787,598},[197]={866,5796,598},[198]={672,5811,598},[199]={543,5830,598},[200]={353,5871,598},[201]={226,5898,598},[202]={33,5929,598},[203]={-94,5949,598},[204]={-288,5975,598},[205]={-416,5992,598},[206]={-610,6013,598},[207]={-740,6027,598},[208]={-934,6047,598},[209]={-1063,6060,598},[210]={-1257,6080,598},[211]={-1386,6093,598},[212]={-1580,6113,598},[213]={-1710,6119,598},[214]={-1905,6127,598},[215]={-2035,6133,598},[216]={-2229,6141,598},[217]={-2359,6147,598},[218]={-2554,6155,598},[219]={-2684,6161,598},[220]={-2852,6135,598},[221]={-2965,6166,598},[222]={-3103,6138,598},[223]={-3103,6138,598},[224]={-3103,6138,575},[225]={-3103,6138,512},[226]={-3103,6138,430},[227]={-3103,6138,350},[228]={-3103,6138,289},[229]={-3103,6138,269},[230]={-3103,6138,191},[231]={-3103,6138,146},[232]={-3103,6138,86},[233]={-3103,6138,26}}},{"npc_dota_creep_badguys_ranged",3,348,55,64,{[183]={4565,4050,348},[184]={4400,3998,348},[185]={4282,3949,348},[186]={4132,3845,348},[187]={4073,3729,348},[188]={3984,3556,348},[189]={3924,3440,348},[190]={3800,3290,348},[191]={3716,3190,348},[192]={3590,3042,348},[193]={3506,2943,348},[194]={3379,2794,348},[195]={3295,2695,348},[196]={3169,2547,348},[197]={3084,2448,348},[198]={3014,2366,348},[199]={2930,2267,348},[200]={2797,2124,348},[201]={2698,2040,348},[202]={2550,1913,348}}},{"npc_dota_creep_badguys_flagbearer",3,598,38,43,{[183]={4475,3760,598},[184]={4382,3614,598},[185]={4290,3522,598},[186]={4150,3387,598},[187]={4055,3297,598},[188]={3914,3163,598},[189]={3820,3073,598},[190]={3680,2937,598},[191]={3587,2847,598},[192]={3447,2711,598},[193]={3353,2621,598},[194]={3214,2485,598},[195]={3120,2394,598},[196]={2980,2258,598},[197]={2887,2168,598},[198]={2740,2040,598},[199]={2641,1956,598}}},{"npc_dota_creep_badguys_flagbearer",3,598,38,43,{[183]={3189,5755,598},[184]={3069,5758,598},[185]={2939,5760,598},[186]={2744,5764,598},[187]={2614,5766,598},[188]={2419,5769,598},[189]={2289,5772,598},[190]={2095,5775,598},[191]={1965,5776,598},[192]={1770,5778,598},[193]={1640,5779,598},[194]={1445,5781,598},[195]={1315,5782,598},[196]={1120,5783,598},[197]={990,5784,598},[198]={795,5799,598},[199]={666,5810,598},[200]={474,5845,598},[201]={347,5872,598},[202]={155,5908,598},[203]={27,5929,598},[204]={-112,5942,598},[205]={-242,5950,598},[206]={-436,5965,598},[207]={-565,5981,598},[208]={-759,6005,598},[209]={-888,6021,598},[210]={-1027,6039,598},[211]={-1156,6055,598},[212]={-1350,6079,598},[213]={-1479,6095,598},[214]={-1673,6111,598},[215]={-1803,6118,598},[216]={-1998,6127,598},[217]={-2128,6133,598},[218]={-2322,6143,598},[219]={-2452,6150,598},[220]={-2647,6161,598},[221]={-2755,6165,598},[222]={-2877,6142,598},[223]={-2949,6175,598},[224]={-3095,6209,598},[225]={-3095,6209,598},[226]={-3095,6209,598},[227]={-3095,6209,598},[228]={-3095,6209,598},[229]={-3095,6209,598},[230]={-3095,6209,598},[231]={-3095,6209,598},[232]={-3095,6209,598},[233]={-3095,6209,598},[234]={-3095,6209,598},[235]={-3095,6209,598},[236]={-3095,6209,579},[237]={-3095,6209,581},[238]={-3095,6209,559},[239]={-3095,6209,560}}},{"npc_dota_creep_badguys_ranged",3,348,55,64,{[183]={3436,5896,348},[184]={3273,5898,348},[185]={3143,5900,348},[186]={2957,5902,348},[187]={2827,5904,348},[188]={2632,5905,348},[189]={2502,5907,348},[190]={2307,5908,348},[191]={2177,5909,348},[192]={1982,5911,348},[193]={1852,5912,348},[194]={1657,5913,348},[195]={1527,5913,348},[196]={1332,5914,348},[197]={1202,5915,348},[198]={1007,5915,348},[199]={877,5922,348},[200]={689,5933,348},[201]={561,5951,348},[202]={370,5971,348},[203]={241,5967,348},[204]={46,5962,348},[205]={-83,5958,348},[206]={-278,5968,348},[207]={-408,5975,348},[208]={-602,5995,348},[209]={-731,6010,348},[210]={-882,6028,348},[211]={-1011,6043,348},[212]={-1204,6066,348},[213]={-1333,6081,348},[214]={-1527,6103,348},[215]={-1657,6112,348},[216]={-1852,6118,348},[217]={-1982,6123,348},[218]={-2176,6131,348},[219]={-2306,6136,348},[220]={-2501,6145,348},[221]={-2631,6141,348},[222]={-2694,6130,348},[223]={-2694,6130,348},[224]={-2694,6130,348},[225]={-2694,6130,348},[226]={-2694,6130,348},[227]={-2694,6130,348},[228]={-2694,6130,348},[229]={-2694,6130,348},[230]={-2694,6130,348},[231]={-2694,6130,348},[232]={-2694,6130,348},[233]={-2694,6130,348},[234]={-2694,6130,348},[235]={-2694,6130,348},[236]={-2694,6130,348},[237]={-2694,6130,348},[238]={-2694,6130,348},[239]={-2694,6130,348}}},{"npc_dota_creep_goodguys_melee",2,598,38,43,{[234]={-6242,4175,598},[235]={-6237,4305,598},[236]={-6230,4500,598},[237]={-6225,4630,598},[238]={-6218,4825,598},[239]={-6213,4955,598}}},{"npc_dota_creep_goodguys_flagbearer",2,598,38,43,{[235]={-6243,4155,598},[236]={-6236,4350,598},[237]={-6231,4480,598},[238]={-6224,4675,598},[239]={-6219,4805,598}}},{"npc_dota_creep_goodguys_melee",2,598,38,43,{[236]={-6240,4226,598},[237]={-6235,4356,598},[238]={-6228,4551,598},[239]={-6223,4681,598}}},{"npc_dota_creep_goodguys_melee",2,598,38,43,{[236]={-6246,4076,598},[237]={-6241,4206,598},[238]={-6234,4401,598},[239]={-6229,4531,598}}},{"npc_dota_creep_goodguys_ranged",2,348,55,64,{[238]={-6242,4203,348},[239]={-6237,4333,348}}}}
local renew={{1740,"npc_dota_neutral_gnoll_assassin",8371.0,1277.5,490,490,17,20},{1740,"npc_dota_neutral_gnoll_assassin",8327.9,1213.1,490,490,17,20},{1740,"npc_dota_neutral_gnoll_assassin",8443.3,1280.7,490,490,17,20},{1800,"npc_dota_neutral_mud_golem",1246.7,4158.2,870,870,21,23},{1800,"npc_dota_neutral_odobenus_frostmage",1972.9,7818.2,690,690,33,36},{1800,"npc_dota_neutral_froglet",-4223.5,8116.4,790,790,26,31},{1800,"npc_dota_neutral_satyr_soulstealer",1082.1,2582.6,720,720,18,20},{1800,"npc_dota_neutral_harpy_storm",8467.8,1243.8,590,590,26,29},{1800,"npc_dota_neutral_grown_frog",323.9,7619.2,1020,1020,39,43},{1800,"npc_dota_neutral_harpy_scout",-3910.7,4829.5,490,490,15,18},{1800,"npc_dota_neutral_grown_frog_mage",385.2,7646.7,990,990,38,43},{1800,"npc_dota_neutral_satyr_hellcaller",-4777.0,3848.3,1220,1220,62,68},{1800,"npc_dota_neutral_mud_golem",-2534.8,3814.2,870,870,21,23},{1800,"npc_dota_neutral_harpy_scout",8379.9,1322.1,490,490,15,18},{1800,"npc_dota_neutral_froglet",-4162.4,8136.1,790,790,26,31},{1800,"npc_dota_neutral_harpy_storm",-3977.8,4855.2,590,590,26,29},{1800,"npc_dota_neutral_odobenus_footman",2035.6,7857.2,590,590,19,24},{1800,"npc_dota_neutral_odobenus_footman",2099.1,7841.7,590,590,19,24},{1800,"npc_dota_neutral_satyr_soulstealer",1018.1,2538.6,720,720,18,20},{1800,"npc_dota_neutral_mud_golem",1192.9,4195.3,840,840,20,23},{1800,"npc_dota_neutral_satyr_soulstealer",-4825.1,3913.7,720,720,18,20},{1800,"npc_dota_neutral_mud_golem",-2637.7,3862.8,870,870,21,23},{1800,"npc_dota_neutral_mud_golem",-6451.0,7809.3,840,840,20,23},{1800,"npc_dota_neutral_satyr_hellcaller",1143.4,2551.2,1220,1220,62,68},{1800,"npc_dota_neutral_mud_golem",-6353.2,7761.2,840,840,20,23},{1800,"npc_dota_neutral_harpy_scout",-3873.3,4789.1,490,490,15,18},{1800,"npc_dota_neutral_ancient_frog",-957.3,4972.8,1250,1250,53,56},{1800,"npc_dota_neutral_harpy_scout",8462.1,1305.5,520,520,16,18},{1800,"npc_dota_neutral_satyr_soulstealer",-4775.4,3959.9,720,720,18,20},{1800,"npc_dota_neutral_grown_frog",325.2,7712.5,1020,1020,39,43},{1800,"npc_dota_neutral_ancient_frog",-852.5,4913.6,1250,1250,53,56},{1800,"npc_dota_neutral_froglet_mage",-4305.8,8131.0,790,790,26,31},{1800,"npc_dota_neutral_ancient_frog_mage",-909.8,4920.4,1250,1250,53,56}}
local function mirror(z,t)
 local ix=math.floor((t-1738.69)*2)
 if steps.frame~=ix then
  steps.frame=ix
  for _,a in ipairs(waves) do
   local r=a[6][ix]
   if r and not a.done then
    local p=GetGroundPosition(Vector(r[1],r[2],0),nil)
    if not a.u then
     local v=assert(CreateUnitByName(a[1],p,false,nil,nil,a[2]),a[1])
     steps.lanes=(steps.lanes or 0)+1
     a.u=v v:SetBaseMaxHealth(a[3]) v:SetMaxHealth(a[3]) v:SetHealth(r[3])
     v:SetMinimumGoldBounty(a[4]) v:SetMaximumGoldBounty(a[5])
     v:AddNewModifier(v,nil,"modifier_stunned",{})
    end
    local v=a.u
    if living(v) then
     v:SetAbsOrigin(p) v:SetHealth(math.max(1,math.min(v:GetHealth(),r[3])))
     if dist(z.h:GetAbsOrigin(),p)<1250 then
      a.done=true v:RemoveModifierByName("modifier_stunned")
      steps.released=(steps.released or 0)+1
      v:MoveToPositionAggressive(Vector(a[2]==2 and 3000 or -6200,a[2]==2 and 6100 or 3100,0))
     end
    else a.done=true end
   elseif not r and a.u and not a.done then
    if living(a.u) then UTIL_Remove(a.u) end
    a.done=true
   end
  end
 end
 for _,minute in ipairs({1740,1800}) do
  if t>=minute-1 and t<minute-.15 then
   steps.old={}
   for _,v in ipairs(world()) do if v:GetTeamNumber()==4 then steps.old[v:entindex()]=v end end
  elseif t>=minute+.25 and not steps[minute] then
   steps[minute]=true
   local list=world()
   local remove={}
   for _,a in ipairs(renew) do
    if a[1]==minute then
     local p=GetGroundPosition(Vector(a[3],a[4],0),nil)
     local hit=false
     for _,v in ipairs(list) do
      if v:GetTeamNumber()==4 and steps.old[v:entindex()]~=v and dist(v:GetAbsOrigin(),p)<610 and v:GetUnitName():find("^npc_dota_neutral_") and not v:GetUnitName():find("split") then
       remove[v:entindex()]=v hit=true
      end
     end
     if hit then
      local v=CreateUnitByName(a[2],p,false,nil,nil,4)
      v:SetBaseMaxHealth(a[6]) v:SetMaxHealth(a[6]) v:SetHealth(a[5])
      v:SetMinimumGoldBounty(a[7]) v:SetMaximumGoldBounty(a[8])
      steps.spawn=(steps.spawn or 0)+1
     end
    end
   end
   for _,v in pairs(remove) do UTIL_Remove(v) end
  end
 end
 steps.split=steps.split or {}
 if t>=1766+#steps.split*30 then steps.split[#steps.split+1]=R.gold end
end

local function prep(t)
 if t<1721 then return false end
 if not team[3] then
  local z={h=getH(),dir=1,home={6362,5944},camp={-4032,4672}}
  team[3]=z
  for _,u in ipairs(Entities:FindAllByClassname("npc_dota_tower")) do
   if u:GetUnitName():find("tower1_top") then u:ForceKill(false) end
   if u:GetUnitName():find("tower2_top") then team[u:GetTeamNumber()]={t2=u} end
  end
  z.t2=team[3].t2 team[3]=z
  for _,u in ipairs(world()) do if u:GetTeamNumber()==4 then UTIL_Remove(u) end end
  init(z)
 end
 local z=team[3] local h=z.h
 if t>=1723 and not steps.boot then
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(4):entindex(),Queue=0})
  steps.boot=true
 end
 if t>=1725 and not steps.attrs then
  steps.attrs=true
  h:SetBaseAgility(h:GetBaseAgility()+166-h:GetAgility())
  h:SetBaseStrength(h:GetBaseStrength()+109-h:GetStrength())

  h:CalculateStatBonus(true)
 end
 if t<1738.7 then return false end
 local count,hp,wrong,shift=0,0,0,0
 for _,r in ipairs(snapshot) do
  local p=GetGroundPosition(Vector(r[2],r[3],0),nil)
  local u=assert(CreateUnitByName(r[1],p,false,nil,nil,4),r[1])
  u:SetAbsOrigin(p)
  if u:GetMaxHealth()~=r[5] then u:SetBaseMaxHealth(r[5]) u:SetMaxHealth(r[5]) end
  u:SetHealth(r[4])
  u:SetMinimumGoldBounty(r[6]) u:SetMaximumGoldBounty(r[7])
  hp=hp+u:GetHealth() count=count+1
  if u:GetTeamNumber()~=4 or u:GetHealth()~=r[4] or u:GetMinimumGoldBounty()~=r[6] or u:GetMaximumGoldBounty()~=r[7] then wrong=wrong+1 end
  shift=math.max(shift,dist(p,u:GetAbsOrigin()))
 end
 beginGrowth(z) z.bf=t z.arm=1
 h:SetGold(489,true) h:SetGold(299,false)
 h:SetAbsOrigin(GetGroundPosition(Vector(1888,2592,0),nil))
 h:RemoveModifierByName("modifier_invulnerable")
 if h:GetItemInSlot(15) then h:RemoveItem(h:GetItemInSlot(15)) end h:SetHealth(math.min(2380,h:GetMaxHealth())) h:SetMana(1323)
 local b=h:FindAbilityByName("antimage_blink")
 b:EndCooldown()
 steps.at=t
 local seen=0
 for _,unit in ipairs(world()) do if unit:GetTeamNumber()==4 then seen=seen+1 end end
 steps.check=string.format("CHECK visible%d origin %.1f %.1f speed %.1f",seen,h:GetAbsOrigin().x,h:GetAbsOrigin().y,h:GetMoveSpeedModifier(h:GetBaseMoveSpeed(),false))
 steps.report=string.format("SNAP %.2f count%d hp%d bad%d shift%.1f",t,count,hp,wrong,shift)
 steps.stats=string.format("HERO %d xp%d hp%d/%d mp%.0f/%d agi%.1f dmg%.1f atk%.3f blink%d",h:GetLevel(),h:GetCurrentXP(),h:GetHealth(),h:GetMaxHealth(),h:GetMana(),h:GetMaxMana(),h:GetAgility(),h:GetAverageTrueAttackDamage(nil),h:GetSecondsPerAttack(false),b:GetLevel())
 print(steps.report) print(steps.stats)
 started=true return true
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
local function stalledCreep(z,t,id,hp)
 local w=z.waitCreep
 if not w or w.id~=id or t-w.seen>.25 or hp<w.hp then
  z.waitCreep={id=id,hp=hp,start=t,seen=t}
  return false
 end
 w.seen=t w.hp=hp
 return t-w.start>=1.2
end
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
 if z.dir==1 and not ready and not urgent and not focus[id] and close<=180 then
  if stalledCreep(z,t,id,target:GetHealth()) then
   z.waitCreep=nil ready=true
   z.breaks=(z.breaks or 0)+1
   print("BREAK "..t.." hp "..target:GetHealth().." cap "..lethal(h,target))
  end
 else z.waitCreep=nil end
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
-- Five attacks, current camp only. hp and damage are post-armor estimates.
local function focusSearch(a,current)
 local n=#a
 local beam={{hp={},cost=0,last=current}}
 for i,v in ipairs(a) do beam[1].hp[i]=v.hp end
 for depth=1,5 do
  local nexts={}
  for _,s in ipairs(beam) do
   for i,v in ipairs(a) do
    if s.hp[i]>0 then
     local switch=s.last and s.last~=i
     local cost=s.cost+(switch and .035 or 0)
     if depth==1 then cost=cost+math.max(0,v.d-185)/255 end
     local remain,maxhit,alive=0,0,0
     local hp={}
     for j,w in ipairs(a) do
      local damage=i==j and w.main or w.splash*v.cover[j]
      hp[j]=math.max(0,s.hp[j]-damage)
      if hp[j]>0 then
       local hits=hp[j]/w.main
       remain=remain+hits
       maxhit=math.max(maxhit,hits)
       alive=alive+1
      end
     end
     local score=cost+.57*maxhit+.43*remain+.09*math.ceil(maxhit)
     nexts[#nexts+1]={first=s.first or i,hp=hp,last=i,cost=cost,score=score,done=alive==0}
    end
   end
  end
  table.sort(nexts,function(x,y) if x.score==y.score then return x.first<y.first end return x.score<y.score end)
  if #nexts==0 then return 1 end
  if nexts[1].done or depth==5 then return nexts[1].first end
  beam={}
  for k=1,math.min(12,#nexts) do beam[k]=nexts[k] end
 end
end
local function focusPick(z,t,list,nearest)
 local h=z.h
 local p=h:GetAbsOrigin()
 local a,current={},nil
 local raw=h:GetAverageTrueAttackDamage(nil)
 for _,u in ipairs(list) do
  local q=u:GetAbsOrigin()
  local d=dist(p,q)
  if d<800 then
   local armor=u:GetPhysicalArmorValue(false)
   local scale=1-.06*armor/(1+.06*math.abs(armor))
   local main=(raw+10+math.min(40,u:GetMana()*.5))*scale
   a[#a+1]={u=u,q=q,d=d,hp=u:GetHealth(),main=main,splash=raw*.48*scale,cover={}}
   if u==z.target then current=#a end
  end
 end
 if #a<2 or #a>7 then return nearest end
 if current and z.focusLock and t-z.focusLock<1.05 and (z.focusHit or 0)<=z.focusLock then return z.target end
 if current and z.focusCalc and (z.focusHit or 0)<=z.focusCalc and t-z.focusCalc<.95 then return z.target end
 z.focusCalc=t
 for i,v in ipairs(a) do
  local dx,dy=v.q.x-p.x,v.q.y-p.y
  for j,w in ipairs(a) do
   local rx,ry=w.q.x-v.q.x,w.q.y-v.q.y
   local proj=(rx*dx+ry*dy)/math.max(v.d,1)
   local lateral=math.abs(rx*dy-ry*dx)/math.max(v.d,1)
   v.cover[j]=(proj>=-105 and proj<600 and lateral<155+.32*math.max(proj,0)) and 1 or .15
  end
 end
 local target=a[focusSearch(a,current)].u
 if target~=z.target then z.focusLock=t end
 return target
end

local function plan(z,t,list)
 if z.dir==1 then
 list=FindUnitsInRadius(3,Vector(0,0,0),nil,FIND_UNITS_EVERYWHERE,DOTA_UNIT_TARGET_TEAM_BOTH,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_NONE,FIND_ANY_ORDER,false)
 end
 local p=z.h:GetAbsOrigin()
 if z.dir==1 then
  local ev=rescue.events[#rescue.events]
  if ev and ev.jump and not ev.checked then
   local ab=z.h:FindAbilityByName("antimage_blink")
   local cd=ab:GetCooldownTimeRemaining()
   if cd<=.05 and t-ev.t<1.05 and dist(p,ev.p)<105 then return end
   ev.checked=true
   print(string.format("ACK %.1f cd %.2f shift %.0f",ev.t,cd,dist(p,ev.p)))
   ev.result=string.format("ACK %.1f cd %.2f shift %.0f",ev.t,cd,dist(p,ev.p))
   if cd<=.05 and dist(p,ev.p)<105 then rescue.at=t-1.9 end
  end
 end
 if z.dir==1 and observe(z,t,p,list) then rescue.anchor=nil return end
 if z.dir==1 and t<(rescue.wait or 0) then return end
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
  if creep and best<=near and n==0 and selected and H.front and selected.units[H.front] and H.eta>0 and side(z,H.meet)>0 and dist(p,H.meet)>650 then
   mode="go" dest=H.meet
  elseif creep and best<=near then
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
 if z.dir==1 then
  local objective=mode=="go" and dest or (mode=="camp" and target and target:GetAbsOrigin() or (creep and creep:GetAbsOrigin()))
  if objective and rebound(z,t,p,dist(p,objective)) and escape(z,t,p,objective) then
   rescue.redirect=(rescue.redirect or 0)+1
   rescue.repeatUntil=nil
   return
  end
  if objective and jammed(z,t,p,dist(p,objective)) and escape(z,t,p,objective) then return end
 end
 if z.dir==1 and R.active and R.active.useBlink then
  if mode=="camp" then dest=target:GetAbsOrigin() elseif mode=="line" and creep then dest=creep:GetAbsOrigin() end
 end
 if dest and ((z.dir<0 and mode=="go" and dist(p,dest)>820) or
    (z.dir==1 and R.active and R.active.useBlink and dist(p,dest)>0)) and t-(z.blink or -5)>1 then
  local ab=z.h:FindAbilityByName("antimage_blink")
  if ab and ab:IsFullyCastable() then
   local point=p+(dest-p):Normalized()*math.min(z.dir==1 and H.range or 960,z.dir==1 and math.max(dist(p,dest)-140,dist(p,dest)*.5) or dist(p,dest)-140)
   if side(z,point)>145 then
    if z.dir==1 then R.active.useBlink=false F.order=t F.distance=dist(p,point) F.goal=dist(p,dest) end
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
  if z.dir==1 and z.bf and selected then
   local candidates={}
   for _,u in ipairs(list) do
    if neutral(u) and visible[u:entindex()] and selected.units[u:entindex()] and side(z,u:GetAbsOrigin())>=0 and dist(u:GetAbsOrigin(),wild:GetAbsOrigin())<=600 then
     candidates[#candidates+1]=u
    end
   end
   if #candidates>=2 then
    local bestUnit=focusPick(z,t,candidates,wild)
    if bestUnit~=wild and bestUnit~=z.target then z.changed=(z.changed or 0)+1 end
    target=bestUnit
   end
  end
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
local rim={bad=0,back=0,check={}}
local function openPoint(q)
 local p=GetGroundPosition(q,nil)
 return GridNav:IsTraversable(p) and not GridNav:IsBlocked(p)
end
local function protect(z,p)
 local q=safe(z,p)
 local clear=openPoint(q)
 if not clear then rim.bad=rim.bad+1 end
 local old=rim.prior
 if old and dist(old,p)<160 and openPoint(old) and side(z,old)>95 then
  q=old rim.back=rim.back+1
 end
 if not openPoint(q) then
  local best=math.huge
  for i=0,15 do
   local u=Vector(math.cos(i*math.pi/8),math.sin(i*math.pi/8),0)
   for j=1,4 do
    local v=GetGroundPosition(p+u*(j*48),nil)
    if side(z,v)>=95 and openPoint(v) and dist(p,v)<best then best=dist(p,v) q=v end
   end
  end
 end
 rim.check[#rim.check+1]=string.format("EDGE %.1f at %.0f %.0f clear %s to %.0f %.0f",now(),p.x,p.y,tostring(clear),q.x,q.y)
 z.lastOrder=nil z.moving=nil
 return q
end
local function reportEdge()
 for j=math.max(1,#rim.check-3),#rim.check do print(rim.check[j]) end
 print("BOUNDARY "..#rim.check.." bad "..rim.bad.." back "..rim.back)
 for _,p in ipairs({Vector(-5571,3982,0),Vector(-5559,3979,0)}) do
  local q=GetGroundPosition(p,nil)
  local near=GridNav:GetAllTreesAroundPoint(q,100,false)
  print("CHECK "..p.x.." open "..tostring(openPoint(q)).." trees "..#near)
 end
end
local function run()
 local state=GameRules:State_Get()
 if state>=DOTA_GAMERULES_STATE_POST_GAME then speed(speed0) return nil end
 if state<DOTA_GAMERULES_STATE_PRE_GAME or GameRules:IsGamePaused() then return .1 end
 if not speed0 then speed0=Convars:GetFloat("host_timescale") speed(14) end
 if state<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or not getH() then return .1 end
 local t=now()
 if not started and not prep(t) then return t<1720 and .15 or .03 end

 local z=team[3]

 mirror(z,t)
 if t>=1858 then
  z.h:Stop() speed(speed0) started=false
  print(steps.report) print(steps.stats) print(steps.check)
  for _,v in ipairs(steps.rows or {}) do print(v) end
  print("SPAWN "..(steps.spawn or 0).." lanes "..(steps.lanes or 0).." released "..(steps.released or 0))
  print("SPLIT "..table.concat(steps.split or {}," "))
  print(string.format("END122 %.2f G%d L%d N%d LH%d W%d blink%d clip%d speed%.1f",t,R.gold,R.why[13] or 0,R.why[14] or 0,z.lh,z.wild,H.actual,z.clip,Convars:GetFloat("host_timescale")))
  return nil
 end
 local list
 if not steps.scan or t>=steps.scan then list=world() steps.scan=t+.13 end
 for i=3,3 do
  local z=team[i] local p=z.h:GetAbsOrigin()
  if i==3 then
   if H.prevPos and dist(H.prevPos,p)>1020 and t-H.posT<.4 then
 H.jumps=(H.jumps or 0)+1 H.jumpMax=math.max(H.jumpMax or 0,dist(H.prevPos,p)) end
 H.prevPos=p H.posT=t
   local a=R.active
   if a and a.newSec and not a.arrived and not a.hitAt then
    for _,u in ipairs(a.group) do
     if living(u) and dist(p,u:GetAbsOrigin())<=200 then a.arrived=t break end
    end
   end
   updateRescue(p,t) traceMovement(z,t,p)
   edge=math.min(edge,side(z,p))
   if side(z,p)>95 and side(z,p)<350 and openPoint(p) then rim.prior=p end
   if side(z,p)>=0 and side(z,p)<55 then
    contact(t,p)
    z.h:Stop() z.h:SetAbsOrigin(protect(z,p)) z.target=nil z.id=nil z.guard=(z.guard or 0)+1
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
 PrecacheUnitByNameSync("npc_dota_badguys_siege",ctx)
 PrecacheUnitByNameSync("npc_dota_creep_badguys_flagbearer",ctx)
 PrecacheUnitByNameSync("npc_dota_creep_badguys_melee",ctx)
 PrecacheUnitByNameSync("npc_dota_creep_badguys_ranged",ctx)
 PrecacheUnitByNameSync("npc_dota_creep_goodguys_flagbearer",ctx)
 PrecacheUnitByNameSync("npc_dota_creep_goodguys_melee",ctx)
 PrecacheUnitByNameSync("npc_dota_creep_goodguys_ranged",ctx)
 PrecacheUnitByNameSync("npc_dota_goodguys_siege",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_ancient_frog",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_ancient_frog_mage",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_froglet",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_froglet_mage",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_gnoll_assassin",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_grown_frog",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_grown_frog_mage",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_harpy_scout",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_harpy_storm",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_mud_golem",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_odobenus_footman",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_odobenus_frostmage",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_satyr_hellcaller",ctx)
 PrecacheUnitByNameSync("npc_dota_neutral_satyr_soulstealer",ctx)
 for _,r in ipairs(snapshot) do PrecacheUnitByNameSync(r[1],ctx) end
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
