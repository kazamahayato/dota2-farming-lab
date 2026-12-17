local speed0,loaded,ep,stage,at,active,win=nil,false,0,"warm",0,nil,nil
-- melee cap, ranged cap, pressure, approach, buffer, reservation, ranged bonus
local arms={{84,99,3,140,70,35,0,0,0,0},{84,99,3,140,70,35,0,85,0,0},{84,99,3,140,65,32,0,115,0.23,0.16},{84,99,3,140,55,28,40,95,0.3,0.25},{84,99,3,140,70,35,0,110,0.32,0.45},{84,99,3,140,80,38,0,125,0.27,0.1}}
local waves={{["goal"]={-4800,3904},["x"]=154,["y"]=204,["gap"]=72,["width"]=76,["rx"]=33,["ry"]=302,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=-264,["y"]=101,["gap"]=77,["width"]=74,["rx"]=16,["ry"]=259,["hp"]={331,541,524,202},["ally"]={450,493,410,293}},{["goal"]={-4032,4672},["x"]=124,["y"]=145,["gap"]=67,["width"]=78,["rx"]=-18,["ry"]=281,["hp"]={397,211,442,306},["ally"]={536,415,319,199}},{["goal"]={-6592,7744},["x"]=-251,["y"]=178,["gap"]=59,["width"]=76,["rx"]=-62,["ry"]=270,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=-243,["y"]=107,["gap"]=92,["width"]=79,["rx"]=28,["ry"]=280,["hp"]={538,356,440,248},["ally"]={287,289,430,271}},{["goal"]={-4032,832},["x"]=-226,["y"]=149,["gap"]=58,["width"]=93,["rx"]=7,["ry"]=291,["hp"]={511,323,182,271},["ally"]={459,505,381,264}},{["goal"]={-4032,4672},["x"]=148,["y"]=171,["gap"]=57,["width"]=75,["rx"]=58,["ry"]=262,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-6592,7744},["x"]=-301,["y"]=77,["gap"]=63,["width"]=81,["rx"]=13,["ry"]=291,["hp"]={165,507,239,259},["ally"]={520,342,366,250}},{["goal"]={-4800,3904},["x"]=-199,["y"]=57,["gap"]=91,["width"]=84,["rx"]=77,["ry"]=278,["hp"]={487,246,289,308},["ally"]={490,406,489,259}},{["goal"]={-4032,832},["x"]=-127,["y"]=135,["gap"]=77,["width"]=70,["rx"]=-77,["ry"]=280,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,4672},["x"]=-139,["y"]=98,["gap"]=76,["width"]=82,["rx"]=-69,["ry"]=306,["hp"]={274,405,329,307},["ally"]={300,466,479,274}},{["goal"]={-6592,7744},["x"]=-166,["y"]=57,["gap"]=66,["width"]=74,["rx"]=-47,["ry"]=288,["hp"]={294,474,332,249},["ally"]={510,395,399,202}},{["goal"]={-4800,3904},["x"]=-291,["y"]=144,["gap"]=75,["width"]=86,["rx"]=-60,["ry"]=245,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=-236,["y"]=258,["gap"]=57,["width"]=94,["rx"]=-36,["ry"]=246,["hp"]={261,183,204,120},["ally"]={560,532,366,264}},{["goal"]={-4032,4672},["x"]=219,["y"]=182,["gap"]=50,["width"]=79,["rx"]=11,["ry"]=278,["hp"]={421,533,218,285},["ally"]={364,556,488,235}},{["goal"]={-6592,7744},["x"]=249,["y"]=140,["gap"]=78,["width"]=79,["rx"]=11,["ry"]=257,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=218,["y"]=132,["gap"]=51,["width"]=77,["rx"]=-61,["ry"]=304,["hp"]={430,414,296,311},["ally"]={524,410,395,276}},{["goal"]={-4032,832},["x"]=178,["y"]=238,["gap"]=73,["width"]=71,["rx"]=31,["ry"]=308,["hp"]={368,390,254,197},["ally"]={479,434,271,221}},{["goal"]={-4032,4672},["x"]=320,["y"]=254,["gap"]=90,["width"]=69,["rx"]=30,["ry"]=271,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-6592,7744},["x"]=-175,["y"]=116,["gap"]=59,["width"]=94,["rx"]=-57,["ry"]=274,["hp"]={167,178,215,310},["ally"]={514,465,416,195}},{["goal"]={-4800,3904},["x"]=214,["y"]=250,["gap"]=71,["width"]=80,["rx"]=71,["ry"]=254,["hp"]={279,178,315,293},["ally"]={498,426,304,285}},{["goal"]={-4032,832},["x"]=259,["y"]=164,["gap"]=60,["width"]=69,["rx"]=25,["ry"]=247,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,4672},["x"]=284,["y"]=71,["gap"]=45,["width"]=83,["rx"]=47,["ry"]=291,["hp"]={265,312,374,260},["ally"]={416,419,340,213}},{["goal"]={-6592,7744},["x"]=-243,["y"]=155,["gap"]=51,["width"]=72,["rx"]=-48,["ry"]=254,["hp"]={366,221,180,140},["ally"]={360,507,498,239}},{["goal"]={-4800,3904},["x"]=-194,["y"]=63,["gap"]=58,["width"]=81,["rx"]=-20,["ry"]=246,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=-163,["y"]=204,["gap"]=55,["width"]=86,["rx"]=44,["ry"]=288,["hp"]={542,304,397,185},["ally"]={514,541,381,265}},{["goal"]={-4032,4672},["x"]=263,["y"]=122,["gap"]=64,["width"]=89,["rx"]=15,["ry"]=249,["hp"]={457,363,254,275},["ally"]={416,455,442,246}},{["goal"]={-6592,7744},["x"]=-222,["y"]=227,["gap"]=87,["width"]=87,["rx"]=18,["ry"]=245,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=228,["y"]=142,["gap"]=64,["width"]=78,["rx"]=-53,["ry"]=248,["hp"]={303,372,210,131},["ally"]={428,516,412,275}},{["goal"]={-4032,832},["x"]=-212,["y"]=75,["gap"]=70,["width"]=68,["rx"]=12,["ry"]=297,["hp"]={183,370,507,281},["ally"]={316,533,426,174}},{["goal"]={-4032,4672},["x"]=282,["y"]=217,["gap"]=86,["width"]=91,["rx"]=53,["ry"]=298,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-6592,7744},["x"]=-279,["y"]=155,["gap"]=84,["width"]=81,["rx"]=-10,["ry"]=292,["hp"]={451,296,533,279},["ally"]={351,452,439,259}},{["goal"]={-4800,3904},["x"]=-290,["y"]=92,["gap"]=88,["width"]=77,["rx"]=-61,["ry"]=269,["hp"]={416,366,161,287},["ally"]={388,351,522,277}},{["goal"]={-4032,832},["x"]=-202,["y"]=258,["gap"]=66,["width"]=68,["rx"]=-16,["ry"]=268,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,4672},["x"]=-148,["y"]=156,["gap"]=77,["width"]=96,["rx"]=61,["ry"]=297,["hp"]={294,276,295,271},["ally"]={491,454,363,306}},{["goal"]={-6592,7744},["x"]=-229,["y"]=166,["gap"]=72,["width"]=75,["rx"]=65,["ry"]=298,["hp"]={192,456,504,137},["ally"]={444,319,427,217}},{["goal"]={-4800,3904},["x"]=-173,["y"]=119,["gap"]=45,["width"]=86,["rx"]=0,["ry"]=255,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=292,["y"]=105,["gap"]=64,["width"]=85,["rx"]=71,["ry"]=304,["hp"]={249,325,424,229},["ally"]={271,300,389,216}},{["goal"]={-4032,4672},["x"]=-182,["y"]=109,["gap"]=75,["width"]=90,["rx"]=60,["ry"]=297,["hp"]={441,256,238,270},["ally"]={427,420,327,251}},{["goal"]={-6592,7744},["x"]=211,["y"]=230,["gap"]=93,["width"]=95,["rx"]=76,["ry"]=290,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=-299,["y"]=167,["gap"]=82,["width"]=76,["rx"]=-73,["ry"]=266,["hp"]={420,230,312,246},["ally"]={328,441,343,208}},{["goal"]={-4032,832},["x"]=207,["y"]=86,["gap"]=58,["width"]=78,["rx"]=47,["ry"]=281,["hp"]={240,397,503,182},["ally"]={418,421,367,216}},{["goal"]={-4032,4672},["x"]=210,["y"]=66,["gap"]=77,["width"]=97,["rx"]=40,["ry"]=287,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-6592,7744},["x"]=-302,["y"]=224,["gap"]=68,["width"]=69,["rx"]=66,["ry"]=276,["hp"]={472,214,200,189},["ally"]={309,548,456,249}},{["goal"]={-4800,3904},["x"]=-217,["y"]=250,["gap"]=70,["width"]=93,["rx"]=13,["ry"]=247,["hp"]={424,375,523,213},["ally"]={355,328,376,188}},{["goal"]={-4032,832},["x"]=-173,["y"]=139,["gap"]=66,["width"]=87,["rx"]=-16,["ry"]=306,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,4672},["x"]=144,["y"]=204,["gap"]=52,["width"]=86,["rx"]=59,["ry"]=278,["hp"]={367,328,361,297},["ally"]={358,486,558,211}},{["goal"]={-6592,7744},["x"]=-315,["y"]=133,["gap"]=64,["width"]=70,["rx"]=68,["ry"]=245,["hp"]={423,404,317,183},["ally"]={306,337,358,269}},{["goal"]={-4800,3904},["x"]=-175,["y"]=136,["gap"]=70,["width"]=81,["rx"]=72,["ry"]=265,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4032,832},["x"]=196,["y"]=158,["gap"]=62,["width"]=79,["rx"]=-71,["ry"]=287,["hp"]={348,209,256,293},["ally"]={359,472,346,178}},{["goal"]={-4032,4672},["x"]=252,["y"]=228,["gap"]=73,["width"]=96,["rx"]=23,["ry"]=294,["hp"]={425,473,379,204},["ally"]={278,359,273,248}},{["goal"]={-6592,7744},["x"]=261,["y"]=201,["gap"]=93,["width"]=81,["rx"]=-21,["ry"]=260,["hp"]={562,562,562,312},["ally"]={562,562,562,312}},{["goal"]={-4800,3904},["x"]=157,["y"]=96,["gap"]=92,["width"]=96,["rx"]=-15,["ry"]=250,["hp"]={476,491,498,126},["ally"]={390,439,439,177}},{["goal"]={-4032,832},["x"]=232,["y"]=55,["gap"]=81,["width"]=84,["rx"]=-43,["ry"]=275,["hp"]={504,275,260,269},["ally"]={327,295,464,278}}}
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
 if a[8]>0 then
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

