-- One episode = one contested wave. Learn an upper confidence bound bandit over gates.
local speed0,loaded,ep,stage,at,active,win=nil,false,0,"warm",0,nil,nil
local arms={{85,100,1,118},{86,103,0.5,145},{88,101,2,110},{84,99,3,140}}
local trainN,testN=24,60
local blocks={}
local initial=401
local A={}
local records={}
for j=1,#arms do A[j]={n=0,g=0,lh=0} end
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
   active.dead=active.dead+1
   if e.entindex_attacker==h:entindex() then
    active.k=active.k+1
    if active.id==e.entindex_killed and time()-active.issued<=1.25 then active.aim=active.aim+1 end
   end
  end
 end,nil)
 emit("BOOT")
end
local function choose(explore)
 local best,top=1,-1
 for j,a in ipairs(A) do
  if a.n==0 then return j end
  local v=a.g/a.n
  if explore then v=v+145*math.sqrt(math.log(ep+1)/a.n) end
  if v>top then top,best=v,j end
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
-- Position for incoming damage. Never issue an attack above the conservative last-hit cap.
local function act(z,t)
 local a=arms[z.j]
 local p=h:GetAbsOrigin()
 local target,rank,close,ready=nil,1e9,nil,false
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
   local r=(hp-cap)/(1+a[3]*f)+.04*d
   if hp<=cap then r=-1000+hp-.5*cap-a[3]*10*f+.04*d end
   if r<rank then target,rank,close,ready=u,r,d,hp<=cap end
  end
 end
 if z.id then h:Stop() z.id=nil z.moving=nil end
 if not target then return end
 local id=target:entindex()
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
  j=choose(true)
  seed=A[j].n%8+1
  tag="train"
 else
  seed=initial+n-1
  tag="test"
  j=win
 end
 h:Stop() h:SetIdleAcquire(false)
 h:SetGold(S.rg,true) h:SetGold(S.ug,false)
 h:SetHealth(S.hp) h:SetMana(S.mp)
 h:SetAbsOrigin(xy({-6300+((seed%2==0) and 145 or -145),3650+seed%3*27}))
 h:SetForwardVector(Vector(0,-1,0))
 assert(h:GetLevel()==S.lvl and money()==S.rg+S.ug,"reset hero")
 local z={j=j,tag=tag,seed=seed,t=time(),money=money(),lh=h:GetLastHits(),k=0,aim=0,gold=0,dead=0,all=0,reason=-1,ids={},state={},orders=0,moves=0,hits=0}
 for q=-1,1 do
  local life=({120+seed*47%169,185+seed*31%171,235+seed*19%203})[(q+1+seed)%3+1]
  local u=lane(2,false,q*78,-45,life)
  z.ids[u:entindex()]=true
  lane(3,false,q*78,52)
 end
 z.ids[lane(2,true,seed%3*55-55,-255,110+seed*39%179):entindex()]=true
 lane(3,true,0,285)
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
  a.n=a.n+1 a.g=a.g+z.gold a.lh=a.lh+lh
  if ep==trainN then
   win=choose(false)
   emit("PICK "..win)
   for i,b in ipairs(A) do emit("ARM "..i.." "..b.n.." "..b.g.." "..b.lh) end
  end
 end
 if ep>trainN then
  local i=math.ceil((ep-trainN)/20)
  local b=blocks[i] or {lh=0,g=0,hits=0,aim=0,line=""}
  b.lh=b.lh+lh b.g=b.g+z.gold b.hits=b.hits+z.hits b.aim=b.aim+z.aim
  b.line=b.line..lh blocks[i]=b
 end
 print("TAIL wave "..ep.." k "..lh.." hits "..z.hits.." orders "..z.orders)
 clear()
 stage="rest" at=time()+1.4
end
local function finish()
 local total=0
 print("TAIL stray "..(steps.auto or 0).." early "..(steps.early or ""):sub(1,75))
 for j,a in ipairs(A) do print("TAIL arm "..j.." waves "..a.n.." lh "..a.lh.." gold "..a.g) end
 for i,z in ipairs(blocks) do
  print("TAIL "..i.." "..z.line.." sum "..z.lh.."/80 G "..z.g.." hits "..z.hits.." aimed "..z.aim)
  total=total+z.lh
 end
 print("TAIL END "..initial.." policy "..win.." total "..total.."/240 HUD "..h:GetLastHits().." speed "..Convars:GetFloat("host_timescale"))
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
   act(z,t)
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

