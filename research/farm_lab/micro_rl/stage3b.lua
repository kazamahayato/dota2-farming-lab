local speed0,loaded,ep,stage,at,active,win=nil,false,0,"warm",0,nil,nil
-- melee cap, ranged cap, pressure, approach, buffer, reservation, ranged bonus
local arms={{84,99,3,140,70,35,0,0,0,0},{88,101,3,140,70,35,0,100,0.12,0.22},{88,101,3,140,80,43,0,95,0.16,0.1},{87,101,3,140,70,35,0,100,0.15,0.3},{88,101,3,140,85,45,0,100,0.12,0.2},{88,101,3,140,70,35,0,100,0.19,0.35}}
local waves={{["goal"]={-4800,3904},["x"]=223,["y"]=108,["gap"]=78,["width"]=94,["rx"]=22,["ry"]=271,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=-169,["y"]=117,["gap"]=46,["width"]=68,["rx"]=-46,["ry"]=303,["hp"]={332,387,364,152},["ally"]={541,560,332,292}},{["goal"]={-4032,4672},["x"]=164,["y"]=64,["gap"]=70,["width"]=77,["rx"]=6,["ry"]=307,["hp"]={508,548,446,225},["ally"]={488,306,393,247}},{["goal"]={-6592,7744},["x"]=144,["y"]=191,["gap"]=50,["width"]=79,["rx"]=-26,["ry"]=270,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=-298,["y"]=131,["gap"]=75,["width"]=83,["rx"]=1,["ry"]=294,["hp"]={458,536,269,312},["ally"]={326,422,531,222}},{["goal"]={-4032,832},["x"]=-139,["y"]=267,["gap"]=49,["width"]=88,["rx"]=-63,["ry"]=288,["hp"]={394,317,177,218},["ally"]={550,535,433,270}},{["goal"]={-4032,4672},["x"]=215,["y"]=95,["gap"]=95,["width"]=68,["rx"]=2,["ry"]=251,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-6592,7744},["x"]=-143,["y"]=172,["gap"]=73,["width"]=75,["rx"]=61,["ry"]=282,["hp"]={281,519,203,154},["ally"]={407,292,497,278}},{["goal"]={-4800,3904},["x"]=194,["y"]=121,["gap"]=52,["width"]=80,["rx"]=-56,["ry"]=286,["hp"]={533,190,244,210},["ally"]={413,528,335,256}},{["goal"]={-4032,832},["x"]=-191,["y"]=196,["gap"]=61,["width"]=73,["rx"]=79,["ry"]=286,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,4672},["x"]=-253,["y"]=242,["gap"]=89,["width"]=84,["rx"]=-4,["ry"]=292,["hp"]={261,431,189,249},["ally"]={316,332,415,295}},{["goal"]={-6592,7744},["x"]=-265,["y"]=132,["gap"]=49,["width"]=78,["rx"]=34,["ry"]=309,["hp"]={337,303,227,284},["ally"]={437,291,490,171}},{["goal"]={-4800,3904},["x"]=-233,["y"]=259,["gap"]=91,["width"]=82,["rx"]=38,["ry"]=273,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=-210,["y"]=232,["gap"]=45,["width"]=69,["rx"]=43,["ry"]=266,["hp"]={188,307,174,219},["ally"]={278,362,307,243}},{["goal"]={-4032,4672},["x"]=181,["y"]=88,["gap"]=63,["width"]=94,["rx"]=-13,["ry"]=253,["hp"]={442,404,391,184},["ally"]={449,347,416,297}},{["goal"]={-6592,7744},["x"]=299,["y"]=202,["gap"]=79,["width"]=74,["rx"]=32,["ry"]=281,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=-205,["y"]=96,["gap"]=52,["width"]=72,["rx"]=-4,["ry"]=267,["hp"]={252,339,293,210},["ally"]={293,273,287,228}},{["goal"]={-4032,832},["x"]=-164,["y"]=68,["gap"]=75,["width"]=85,["rx"]=65,["ry"]=256,["hp"]={169,543,506,142},["ally"]={547,319,532,215}},{["goal"]={-4032,4672},["x"]=-115,["y"]=52,["gap"]=69,["width"]=85,["rx"]=-56,["ry"]=278,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-6592,7744},["x"]=134,["y"]=254,["gap"]=49,["width"]=68,["rx"]=54,["ry"]=276,["hp"]={287,466,198,251},["ally"]={454,395,396,272}},{["goal"]={-4800,3904},["x"]=296,["y"]=182,["gap"]=51,["width"]=80,["rx"]=-44,["ry"]=295,["hp"]={532,183,525,147},["ally"]={271,336,482,220}},{["goal"]={-4032,832},["x"]=154,["y"]=54,["gap"]=75,["width"]=93,["rx"]=30,["ry"]=257,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,4672},["x"]=-278,["y"]=162,["gap"]=78,["width"]=75,["rx"]=-28,["ry"]=291,["hp"]={408,356,335,162},["ally"]={356,304,464,185}},{["goal"]={-6592,7744},["x"]=113,["y"]=60,["gap"]=66,["width"]=93,["rx"]=75,["ry"]=278,["hp"]={352,293,196,308},["ally"]={525,492,407,243}},{["goal"]={-4800,3904},["x"]=-158,["y"]=120,["gap"]=54,["width"]=90,["rx"]=48,["ry"]=249,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=-133,["y"]=66,["gap"]=85,["width"]=79,["rx"]=41,["ry"]=250,["hp"]={383,275,205,159},["ally"]={403,553,475,300}},{["goal"]={-4032,4672},["x"]=-130,["y"]=143,["gap"]=93,["width"]=77,["rx"]=-42,["ry"]=306,["hp"]={428,217,534,158},["ally"]={449,438,540,226}},{["goal"]={-6592,7744},["x"]=308,["y"]=160,["gap"]=49,["width"]=69,["rx"]=-77,["ry"]=277,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=-290,["y"]=150,["gap"]=75,["width"]=89,["rx"]=3,["ry"]=286,["hp"]={458,336,510,210},["ally"]={299,359,410,255}},{["goal"]={-4032,832},["x"]=-174,["y"]=203,["gap"]=57,["width"]=93,["rx"]=49,["ry"]=277,["hp"]={414,222,468,236},["ally"]={484,558,375,194}},{["goal"]={-4032,4672},["x"]=112,["y"]=152,["gap"]=71,["width"]=90,["rx"]=-31,["ry"]=290,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-6592,7744},["x"]=-187,["y"]=232,["gap"]=65,["width"]=92,["rx"]=70,["ry"]=265,["hp"]={332,152,486,286},["ally"]={558,433,319,189}},{["goal"]={-4800,3904},["x"]=-179,["y"]=176,["gap"]=67,["width"]=71,["rx"]=-26,["ry"]=297,["hp"]={427,510,348,171},["ally"]={510,401,369,306}},{["goal"]={-4032,832},["x"]=313,["y"]=110,["gap"]=86,["width"]=71,["rx"]=56,["ry"]=291,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,4672},["x"]=-185,["y"]=87,["gap"]=60,["width"]=79,["rx"]=-43,["ry"]=297,["hp"]={208,447,435,144},["ally"]={360,495,416,276}},{["goal"]={-6592,7744},["x"]=-273,["y"]=181,["gap"]=49,["width"]=77,["rx"]=-58,["ry"]=251,["hp"]={288,391,354,255},["ally"]={305,394,522,269}},{["goal"]={-4800,3904},["x"]=-265,["y"]=87,["gap"]=78,["width"]=96,["rx"]=-22,["ry"]=290,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=258,["y"]=173,["gap"]=79,["width"]=70,["rx"]=65,["ry"]=275,["hp"]={252,170,312,234},["ally"]={512,386,463,262}},{["goal"]={-4032,4672},["x"]=-281,["y"]=257,["gap"]=67,["width"]=97,["rx"]=-10,["ry"]=309,["hp"]={397,465,489,198},["ally"]={332,349,351,236}},{["goal"]={-6592,7744},["x"]=268,["y"]=91,["gap"]=58,["width"]=68,["rx"]=77,["ry"]=280,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=200,["y"]=221,["gap"]=76,["width"]=73,["rx"]=79,["ry"]=290,["hp"]={233,377,320,182},["ally"]={529,272,478,218}},{["goal"]={-4032,832},["x"]=-216,["y"]=103,["gap"]=93,["width"]=93,["rx"]=29,["ry"]=301,["hp"]={285,199,300,179},["ally"]={559,362,553,207}},{["goal"]={-4032,4672},["x"]=-111,["y"]=140,["gap"]=84,["width"]=89,["rx"]=16,["ry"]=286,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-6592,7744},["x"]=-311,["y"]=160,["gap"]=48,["width"]=74,["rx"]=36,["ry"]=300,["hp"]={348,239,183,247},["ally"]={425,448,369,305}},{["goal"]={-4800,3904},["x"]=130,["y"]=93,["gap"]=93,["width"]=77,["rx"]=31,["ry"]=308,["hp"]={330,537,330,200},["ally"]={451,400,340,200}},{["goal"]={-4032,832},["x"]=314,["y"]=94,["gap"]=56,["width"]=89,["rx"]=77,["ry"]=279,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,4672},["x"]=-303,["y"]=267,["gap"]=77,["width"]=71,["rx"]=57,["ry"]=274,["hp"]={421,509,245,181},["ally"]={384,449,493,290}},{["goal"]={-6592,7744},["x"]=-180,["y"]=151,["gap"]=64,["width"]=73,["rx"]=-20,["ry"]=290,["hp"]={479,331,295,149},["ally"]={461,397,478,264}},{["goal"]={-4800,3904},["x"]=196,["y"]=113,["gap"]=71,["width"]=94,["rx"]=38,["ry"]=254,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=149,["y"]=62,["gap"]=94,["width"]=85,["rx"]=-80,["ry"]=308,["hp"]={482,467,491,168},["ally"]={525,367,324,192}},{["goal"]={-4032,4672},["x"]=320,["y"]=261,["gap"]=66,["width"]=77,["rx"]=-40,["ry"]=249,["hp"]={389,280,320,127},["ally"]={526,526,350,186}},{["goal"]={-6592,7744},["x"]=150,["y"]=82,["gap"]=83,["width"]=97,["rx"]=-69,["ry"]=288,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=281,["y"]=93,["gap"]=87,["width"]=81,["rx"]=30,["ry"]=261,["hp"]={245,301,458,184},["ally"]={559,497,342,222}},{["goal"]={-4032,832},["x"]=255,["y"]=223,["gap"]=65,["width"]=82,["rx"]=56,["ry"]=248,["hp"]={195,359,382,178},["ally"]={426,554,284,246}}}
local trainN,testN=108,72
local blocks={}
local initial=19
local A={}
local records={}
for j=1,#arms do A[j]={n=0,g=0,lh=0,ms=0,dist=0} end
local function time() return GameRules:GetDOTATime(false,false) end
local function speed(v) if v and v>0 then Convars:SetFloat("host_timescale",v) end end
local function emit(s)
 local line="RL "..s
 print(line)
 records[#records+1]=line
end
local function money() return PlayerResource:GetGold(0) end
local function hook(gm)
 gm:SetDamageFilter(function(_,a)
  if active and a.entindex_attacker_const==h:entindex() and active.ids[a.entindex_victim_const] then
   local v=EntIndexToHScript(a.entindex_victim_const)
   if time()-(active.lastDmg or -1)>.10 then
    active.hits=active.hits+1
    if active.id~=a.entindex_victim_const then steps.auto=(steps.auto or 0)+1 end
    if v:GetHealth()>a.damage then
     steps.early=(steps.early or "")..v:GetHealth().."/"..math.floor(a.damage)..","
    end
   end
   active.lastDmg=time()
  end
  return true
 end,gm)
 gm:SetModifyGoldFilter(function(_,a)
  if active and a.player_id_const==0 and a.gold>0 then
   local reason=tonumber(a.reason_const or a.reason)
   if reason==(DOTA_ModifyGold_CreepKill or 13) or reason==13 then active.gold=active.gold+a.gold end
   active.all=active.all+a.gold
   active.reason=reason or -1
  end
  return true
 end,gm)
 ListenToGameEvent("entity_killed",function(e)
  if active and active.ids[e.entindex_killed] then
   active.ids[e.entindex_killed]=nil
   active.dead=active.dead+1 if active.dead==4 then active.dist=math.floor((h:GetAbsOrigin()-active.goal):Length2D()+.5)  active.ms=math.floor(1000*(time()-active.t)+.5) end
   if e.entindex_attacker==h:entindex() then
    active.k=active.k+1
    if active.id==e.entindex_killed and time()-active.issued<=1.25 then active.aim=active.aim+1 end
   end
  end
 end,nil)
 emit("BOOT")
end
local function score(a)
 return (12000*a.lh-a.ms-1000*a.dist/385)/a.n
end
local function choose()
 local best,top=nil,-math.huge
 for j=2,#arms do
  local a=A[j]
  local value=score(a)-(a.lh<.95*4*a.n and 1000000 or 0)
  if value>top then top=value best=j end
 end
 return best
end
local function lane(team,ranged,x,y,hp)
 local name="npc_dota_creep_"..(team==2 and "goodguys_" or "badguys_")..(ranged and "ranged" or "melee")
 local p=xy({-6300+x,3600+y})
 local u=assert(CreateUnitByName(name,p,false,nil,nil,team),name)
 local mx=ranged and 312 or 562
 u:SetBaseMaxHealth(mx) u:SetMaxHealth(mx) u:SetHealth(hp or mx)
 u:SetBaseDamageMin(ranged and 23 or 20) u:SetBaseDamageMax(ranged and 27 or 24)
 u:SetMinimumGoldBounty(ranged and 46 or 35) u:SetMaximumGoldBounty(ranged and 55 or 40)
 u:SetForwardVector(Vector(0,team==2 and 1 or -1,0))
 units[#units+1]={u=u}
 return u
end
-- Reserve the next swing for lethal targets, otherwise soften a healthy creep.
local function act(z,t)
 local a=arms[z.j]
 local p=h:GetAbsOrigin()
 local target,rank,close,ready=nil,1e9,nil,false
 local prep,benefit,urgent=nil,-math.huge,false
 local focus={}
 for _,v in ipairs(units) do
  local u=v.u
  if not u:IsNull() and u:IsAlive() and u:GetTeamNumber()==3 then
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
   local cap=ranged and a[2] or a[1]
   local d=(u:GetAbsOrigin()-p):Length2D()
   local f=focus[id] or 0
   if a[5] then
    if f>0 and hp<=cap+a[6]*f then urgent=true end
    local utility=hp+a[10]*((u:GetAbsOrigin()-z.goal):Length2D()-(p-z.goal):Length2D())-.18*d-12*f+(ranged and a[7] or 0)
    if hp>cap+a[5]+12*f and utility>benefit then prep=u benefit=utility end
   end
   local r=(hp-cap)/(1+a[3]*f)+.04*d
   if hp<=cap then r=-1000+hp-.5*cap-a[3]*10*f+.04*d end
   if r<rank then target,rank,close,ready=u,r,d,hp<=cap end
  end
 end
 if not ready and prep and not urgent then target=prep ready=true end
 if z.id then h:Stop() z.id=nil z.moving=nil end
 if not target then return end
 local id=target:entindex()
 if a[8]>0 and (z.dead>=2 or z.j==3 or z.j==6) then
  local v=target:GetAbsOrigin()
  local aim=v+(z.goal-v):Normalized()*a[8]
  local delay=z.lastDmg and t-z.lastDmg<a[9]
  if (not ready or delay) and (p-aim):Length2D()>28 then
   if z.moving~=id or t-z.lastMove>.13 then
    z.moving=id z.lastMove=t z.moves=z.moves+1
    ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=1,Position=aim,Queue=0})
   end
   return
  end
 end
 if ready then
  z.id=id z.issued=t z.before=z.hits z.orders=z.orders+1
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=4,TargetIndex=id,Queue=0})
 elseif close>a[4] then
  if z.moving~=id or t-z.lastMove>.18 then
   z.moving=id z.lastMove=t z.moves=z.moves+1
   ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=1,Position=target:GetAbsOrigin(),Queue=0})
  end
 else
  if z.moving or t-(z.idle or 0)>.1 then
   ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=10,Queue=0})
   z.moving=nil z.idle=t
  end
 end
end


local function begin()
 ep=ep+1
 local test=ep>trainN
 local n=ep-trainN
 local j,seed,tag
 if not test then
  j=(ep-1)%#arms+1
  seed=math.ceil(ep/#arms)
  tag="train"
 else
  seed=initial+math.floor((n-1)/2)
  local base=n%4==0 or n%4==1
  tag=base and "base" or "test"
  j=base and 1 or win
 end
 local w=waves[seed]
 h:Stop() h:SetIdleAcquire(false)
 h:SetGold(S.rg,true) h:SetGold(S.ug,false)
 h:SetHealth(S.hp) h:SetMana(S.mp)
 h:SetAbsOrigin(xy({-6300+w.x,3600+w.y}))
 h:SetForwardVector(Vector(0,-1,0))
 for i=0,5 do assert(h:GetItemInSlot(i):GetAbilityName()==S.items[i],"inventory") end
 assert(math.abs(h:GetAgility()-52.8)<.2 and math.abs(h:GetAverageTrueAttackDamage(nil)-98)<=1,"stats")
 assert(h:GetLevel()==S.lvl and money()==S.rg+S.ug,"reset hero")
 local z={goal=xy(w.goal),j=j,tag=tag,seed=seed,t=time(),money=money(),lh=h:GetLastHits(),k=0,aim=0,gold=0,dead=0,all=0,reason=-1,ids={},state={},orders=0,moves=0,hits=0}
 for q=-1,1 do
  local u=lane(2,false,q*w.width,-w.gap,w.hp[q+2])
  z.ids[u:entindex()]=true
  lane(3,false,q*w.width,w.gap,w.ally[q+2])
 end
 z.ids[lane(2,true,w.rx,-w.ry,w.hp[4]):entindex()]=true
 lane(3,true,-w.rx,w.ry,w.ally[4])
 active=z
 stage="play"
end
local function endwave()
 local z=active
 active=nil
 h:Stop()
 local lh=h:GetLastHits()-z.lh
 local delta=money()-z.money
 local ok=(z.dead==4 and next(z.ids)==nil and z.k==lh and (lh>0 or z.gold==0) and z.gold==delta and z.gold==z.all and lh<=4)
 emit(string.format("W %d %s %d %d %d %d %d %d %d %d %d %d %d %.2f %d %d",ep,z.tag,z.j,z.seed,lh,z.gold,delta,z.k,z.aim,z.orders,z.moves,z.dead,z.reason,time()-z.t,z.all,ok and 1 or 0))
 assert(ok,"gold/kill mismatch")
 if ep<=trainN then
  local a=A[z.j]
  a.ms=a.ms+z.ms a.dist=a.dist+z.dist
  a.n=a.n+1 a.g=a.g+z.gold a.lh=a.lh+lh
  if ep==trainN then
   win=choose()
   emit("PICK "..win)
   for i,b in ipairs(A) do emit("ARM "..i.." "..b.n.." "..b.g.." "..b.lh) end
  end
 end
 if ep>trainN then
  local i=math.floor((z.seed-initial)/6)*2+(z.tag=="base" and 1 or 2)
  local r=blocks[i] or {lh=0,g=0,ms=0,dist=0,hits=0,line=""}
  r.dist=r.dist+z.dist r.lh=r.lh+lh r.g=r.g+z.gold r.hits=r.hits+z.hits r.ms=r.ms+z.ms
  r.line=r.line..lh blocks[i]=r
 end
 print("SW "..ep.." "..z.tag.." "..z.j.." "..lh.." "..z.ms)
 clear()
 stage="rest" at=time()+1.4
end
local function finish()
 for j,a in ipairs(A) do print(string.format("TRAIN %d LH%d MS%d DIST%d G%d",j,a.lh,a.ms,a.dist,a.g)) end
 for i,r in ipairs(blocks) do print(string.format("PAIR %02d %s MS%d DIST%d G%d",i,r.line,r.ms,r.dist,r.g)) end
 print("THREE END win "..win.." HUD "..h:GetLastHits().." speed "..Convars:GetFloat("host_timescale"))
end
local function run()
 local phase=GameRules:State_Get()
 if phase>=DOTA_GAMERULES_STATE_POST_GAME then speed(speed0) return nil end
 if phase<DOTA_GAMERULES_STATE_PRE_GAME or GameRules:IsGamePaused() then return .1 end
 if PlayerResource:GetPlayerCount()~=1 then speed(speed0) return nil end
 if not speed0 then speed0=Convars:GetFloat("host_timescale") speed(14) emit("WARM "..tostring(speed0)) end
 if phase<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or not getH() then return .1 end
 local t=time()
 if t<596 then return .2 end
 if not loaded then
  speed(speed0)
  loadHero()
  h:AddNewModifier(h,nil,"modifier_invulnerable",{})

  h:SetIdleAcquire(false)
  h:SetAbsOrigin(xy({-6300,3650}))
  h:RemoveModifierByName("modifier_fountain_aura_buff")
  loaded=true
  emit("READY "..tostring(t))
  return .5
 end
 if t>=597.5 and t<599 and h:GetAgility()<50 and not steps.boots then
  steps.boots=true
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(3):entindex(),Queue=0})
 end
 if t<600 then return .03 end
 assert(h:IsAlive() and h:IsInvulnerable() and not h:IsDisarmed(),"protection failed")
 if stage=="warm" then
  GameRules:SetTimeOfDay(.25)
  emit(string.format("START %.3f L%d XP%d dmg%.1f agi%.1f",t,h:GetLevel(),h:GetCurrentXP(),h:GetAverageTrueAttackDamage(nil),h:GetAgility()))
  assert(math.abs(h:GetAgility()-52.8)<.2 and math.abs(h:GetAverageTrueAttackDamage(nil)-98)<=1,"bad stats")
  speed(12)
  begin()
 elseif stage=="rest" then
  if ep==trainN+testN then speed(speed0) finish() return nil end
  if t>=at then begin() end
 elseif stage=="play" then
  local z=active
  if z.dead==4 then stage="settle" h:Stop() at=t+.40
  else
   if t-z.t>=.10 then act(z,t) end
  end
 elseif stage=="settle" and t>=at then endwave() end
 return .025
end
local function tick()
 local ok,delay=pcall(run)
 if not ok then
  speed(speed0)
  if h then h:Stop() end
  emit("ERROR "..tostring(delay):sub(-180))
  return nil
 end
 return delay
end

