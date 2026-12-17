-- Duo growth
local S={["hero"]={-6283.341,3891.904},["courier"]={-843.341,5442.624},["courHP"]=8.0,["lvl"]=7.0,["xp"]=3992.0,["hp"]=818.0,["mp"]=351.0,["rg"]=86.0,["ug"]=223.0,["nw"]=4519.0,["skills"]={"antimage_mana_break","antimage_blink","antimage_mana_break","antimage_counterspell","antimage_blink","antimage_mana_void","antimage_blink"},["items"]={[1]="item_magic_stick",[2]="item_quelling_blade",[15]="item_tpscroll",[3]="item_power_treads",[16]="item_stonefeather_satchel",[17]="item_enhancement_alert",[5]="item_branches",[0]="item_pers",[6]="item_branches",[4]="item_broadsword"}}
S.xp=11798 S.items={[15]="item_tpscroll",[0]="item_wraith_band",[4]="item_magic_wand",[2]="item_power_treads",[16]="item_defiant_shell",[17]="item_enhancement_alert",[1]="item_yasha",[3]="item_bfury"}
S.skills={"antimage_mana_break","antimage_blink","antimage_mana_break","antimage_counterspell","antimage_blink","antimage_mana_void","antimage_blink","antimage_blink","antimage_mana_break","antimage_mana_break","antimage_counterspell","antimage_mana_void","antimage_counterspell"}
local snapshot={{"npc_dota_neutral_tadpole",-4186.10,8194.84,460,460,18,20},
{"npc_dota_neutral_harpy_storm",-3862.46,4797.09,560,560,26,28},
{"npc_dota_neutral_grown_frog",-892.31,4888.56,960,960,38,42},
{"npc_dota_neutral_dark_troll",-4840.65,4004.94,560,560,18,20},
{"npc_dota_neutral_satyr_trickster",2002.28,7892.19,360,360,16,18},
{"npc_dota_neutral_satyr_soulstealer",1933.00,7888.84,660,660,17,19},
{"npc_dota_neutral_satyr_soulstealer",2054.16,7942.87,660,660,17,19},
{"npc_dota_neutral_froglet",384.00,7706.47,760,760,26,30},
{"npc_dota_neutral_mud_golem",-6397.34,7795.38,810,810,20,22},
{"npc_dota_neutral_harpy_scout",8437.12,1261.09,460,460,15,17},
{"npc_dota_neutral_harpy_storm",8486.22,1193.65,560,560,26,28},
{"npc_dota_neutral_dark_troll",1125.00,2619.90,560,560,18,20},
{"npc_dota_neutral_odobenus_footman",1288.56,4141.62,560,560,19,23},
{"npc_dota_neutral_mud_golem",-2617.87,3863.28,810,810,20,22},
{"npc_dota_neutral_mud_golem",-2524.84,3818.38,810,810,20,22},
{"npc_dota_neutral_grown_frog",-827.81,4860.06,960,960,38,42},
{"npc_dota_neutral_harpy_scout",-3949.03,4798.85,460,460,15,17},
{"npc_dota_neutral_dark_troll_warlord",-4809.63,3953.91,1160,1160,41,47},
{"npc_dota_neutral_tadpole",-4256.93,8173.22,460,460,18,20},
{"npc_dota_neutral_tadpole",-4186.32,8056.03,460,460,18,20},
{"npc_dota_neutral_satyr_trickster",2060.40,7871.78,360,360,16,18},
{"npc_dota_neutral_froglet_mage",304.65,7652.68,760,760,26,30},
{"npc_dota_neutral_harpy_scout",8396.10,1304.50,460,460,15,17},
{"npc_dota_neutral_mud_golem",-6360.54,7741.03,810,810,20,22},
{"npc_dota_neutral_froglet",378.82,7649.72,760,760,26,30},
{"npc_dota_neutral_odobenus_footman",1207.59,4170.38,560,560,19,23},
{"npc_dota_neutral_dark_troll",1062.78,2581.88,560,560,18,20},
{"npc_dota_neutral_dark_troll_warlord",993.50,2551.37,1160,1160,41,47},
{"npc_dota_neutral_odobenus_frostmage",1281.15,4232.78,660,660,33,35},
{"npc_dota_neutral_harpy_scout",-3906.25,4832.28,460,460,15,17},
{"npc_dota_neutral_dark_troll",-4733.47,3891.40,560,560,18,20},
{"npc_dota_neutral_grown_frog_mage",-885.94,5001.15,960,960,38,42}}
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
 ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(2):entindex(),Queue=0})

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
 local endv=t>=1200 and 0 or R.V[stateKey(z.h:GetAbsOrigin(),z.bf)] or 0
 local rate=(a.g+1200)/(a.t-600+150)
 local delta=g-rate*dt+endv-value
 R.V[a.origin]=value+.18*delta
 if not a.partial and t<1200 and dt>.05 then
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
 local horizon=math.min(40,1100-t)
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
 if t<840 or t>=1200 or u:GetTeamNumber()~=2 or not lane(u) then return end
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
 return FindUnitsInRadius(3,Vector(0,0,0),nil,20000,DOTA_UNIT_TARGET_TEAM_BOTH,DOTA_UNIT_TARGET_BASIC,DOTA_UNIT_TARGET_FLAG_NONE,FIND_ANY_ORDER,false)
end

local renewed={{"npc_dota_neutral_satyr_trickster",-2597.47,3883.12,360,360,16,18,14},{"npc_dota_neutral_satyr_soulstealer",-2664.28,3816.47,660,660,17,19,14},{"npc_dota_neutral_polar_furbolg_ursa_warrior",-4816.00,3927.78,1010,1010,63,67,4},{"npc_dota_neutral_polar_furbolg_champion",-4888.72,3954.78,760,760,31,39,4},{"npc_dota_neutral_satyr_trickster",-2566.50,3834.28,360,360,16,18,14},{"npc_dota_neutral_ghost",-4000.47,4765.09,560,560,24,26,2},{"npc_dota_neutral_fel_beast",-3868.28,4803.25,460,460,17,19,2},{"npc_dota_neutral_satyr_soulstealer",-2522.12,3893.85,660,660,17,19,14},{"npc_dota_neutral_fel_beast",-3974.22,4815.91,460,460,17,19,2}}
local function prep(t)
 if t<1045 then return false end
 if not team[3] then
  local z={h=getH(),dir=1,home={-5236,4008},camp={-4032,4672}}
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
 if t>=1047 and not steps.boot then
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(2):entindex(),Queue=0})
  steps.boot=true
 end
 if t<1060 then return false end
 local count,hp,wrong,shift=0,0,0,0
 for _,r in ipairs(snapshot) do
  local p=GetGroundPosition(Vector(r[2],r[3],0),nil)
  local u=assert(CreateUnitByName(r[1],p,false,nil,nil,4),r[1])
  steps.original=steps.original or {} steps.original[u:entindex()]=u u:SetAbsOrigin(p)
  if u:GetMaxHealth()~=r[5] then u:SetBaseMaxHealth(r[5]) u:SetMaxHealth(r[5]) end
  u:SetHealth(r[4])
  u:SetMinimumGoldBounty(r[6]) u:SetMaximumGoldBounty(r[7])
  hp=hp+u:GetHealth() count=count+1
  if u:GetTeamNumber()~=4 or u:GetHealth()~=r[4] or u:GetMinimumGoldBounty()~=r[6] or u:GetMaximumGoldBounty()~=r[7] then wrong=wrong+1 end
  shift=math.max(shift,dist(p,u:GetAbsOrigin()))
 end
 beginGrowth(z) z.bf=t z.arm=1
 h:SetGold(164,true) h:SetGold(450,false)
 h:SetAbsOrigin(GetGroundPosition(Vector(-5236.3,4008.3,0),nil))
 h:RemoveModifierByName("modifier_invulnerable")
 h:SetHealth(1093) h:SetMana(484.63)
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
 if not started and not prep(t) then return t<1044 and .15 or .03 end

 local z=team[3]
 if t>=1061.9 and not steps.delivery then
  z.h:AddItem(CreateItem("item_diadem",z.h,z.h))
  z.h:CalculateStatBonus(true) steps.delivery=true
 end
 if t>=1062.3 and not steps.gear then
  steps.gear=string.format("EQUIP %.2f agi%.1f hp%d dmg%.1f atk%.3f",t,z.h:GetAgility(),z.h:GetMaxHealth(),z.h:GetAverageTrueAttackDamage(nil),z.h:GetSecondsPerAttack(false))
 end

 if t>=1079 and t<1079.9 then
  for _,v in ipairs(world()) do if v:GetTeamNumber()==4 then steps.original[v:entindex()]=v end end
 end
 if t>=1079.95 and t<1082 then
  steps.replaced=steps.replaced or {}
  for _,j in ipairs({4,2,14}) do
   if not steps.replaced[j] then
    local center=Vector(snapshot[j][2],snapshot[j][3],0)
    local found=false
    for _,v in ipairs(world()) do
     if v:GetTeamNumber()==4 and dist(v:GetAbsOrigin(),center)<620 and steps.original[v:entindex()]~=v and v:GetUnitName():find("^npc_dota_neutral_") and not v:GetUnitName():find("split") then
      UTIL_Remove(v) found=true
     end
    end
    if found then
     steps.replaced[j]=true
     print("RESTORE "..j.." at "..t)
     for _,r in ipairs(renewed) do
      if r[8]==j then
       local p=GetGroundPosition(Vector(r[2],r[3],0),nil)
       local v=CreateUnitByName(r[1],p,false,nil,nil,4)
       v:SetAbsOrigin(p) v:SetBaseMaxHealth(r[5]) v:SetMaxHealth(r[5]) v:SetHealth(r[4])
       v:SetMinimumGoldBounty(r[6]) v:SetMaximumGoldBounty(r[7])
      end
     end
    end
   end
  end
 end
 if t>=1081.1 and not steps.fresh then
  local counts={}
  for _,v in ipairs(world()) do
   if v:GetTeamNumber()==4 then
    for j,r in ipairs(snapshot) do
     if dist(v:GetAbsOrigin(),Vector(r[2],r[3],0))<750 then counts[j]=(counts[j] or 0)+1 break end
    end
   end
  end
  local list={}
  for j,c in pairs(counts) do list[#list+1]=j.."="..c end
  steps.fresh="FRESH "..table.concat(list," ")
 end
 if t>=1080 and not steps.mid then steps.mid=R.gold end
 if t>=1100 then
  z.h:Stop() speed(speed0) started=false
  print(steps.report) print(steps.stats) print(steps.gear) print(steps.check) print(steps.fresh)
  for _,l in ipairs(steps.rows or {}) do print(l) end
  print(string.format("REPLAY %.2f mid %d gold %d kills %d blink %d clip %d speed %.1f",t,steps.mid,R.gold,z.wild,H.actual,z.clip,Convars:GetFloat("host_timescale")))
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
 for _,r in ipairs(renewed) do PrecacheUnitByNameSync(r[1],ctx) end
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
