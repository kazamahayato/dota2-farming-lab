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
