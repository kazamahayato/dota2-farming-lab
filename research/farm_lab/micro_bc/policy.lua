-- Lua 5.1. The high-level planner supplies focus (1 lane or 3 camp).
local W = require("micro_weights")
local gates = require("micro_gates")
local P = {features=W.features}
local function score(key,x)
 local model=W.models[key]
 local v=model.bias
 for _,tree in ipairs(model.trees) do
  local n=tree[1]
  while n[1]~=0 do
   n=tree[(x[n[1]]<=n[2]) and n[3] or n[4]]
  end
  v=v+n[2]
 end
 return 1/(1+math.exp(-v))
end
P.score=score
local function better(value,old,c,best)
 return not best or value>old or (value==old and (c.x[1]<best.x[1] or (c.x[1]==best.x[1] and c.id<best.id)))
end
function P.decide(k,units,lastOnly)
 assert(k==1 or k==3)
 local limit=gates[lastOnly and "last1" or ("farm"..k)]
 local first,attack,rmax,amax=nil,nil,-1,-1
 for _,c in ipairs(units) do
  local x=c.x
  local r=score("rank"..k,x)
  if better(r,rmax,c,first) then first,rmax=c,r end
  if x[1]<=320 then
   local t=score("timing"..k,x)
   local p=score("lethal"..k,x)
   local kill=p>=W.limits["lethal"..k]
   local s=t*(.8+.2*r)
   if t>=limit[1] and (not lastOnly or kill) and better(s,amax,c,attack) then
    attack,amax=c,s
    c.lethal,c.timing,c.finish=kill,t,p
   end
  end
 end
 if attack then return "attack",attack end
 if not first then return "route" end
 if first.x[1]>195 then return "approach",first end
 return "hold",first
end
-- A lock prevents a second order or a movement command interrupting the swing.
function P.step(state,t,k,units,lastOnly)
 if t<(state.lock or -1) then return "locked" end
 local act,c=P.decide(k,units,lastOnly)
 if act=="attack" then
  local gate=gates[lastOnly and "last1" or ("farm"..k)]
  local f=math.floor(t*30+.5)
  if state.id~=c.id or state.gate~=gate or f-state.prev>2 then state.start=f end
  state.id,state.prev,state.gate=c.id,f,gate
  if f-state.start<gate[2] then return "confirm",c end
  state.lock=t+.43
  state.moving=false
  state.stop=true
 elseif act=="approach" then
  if state.moving==c.id and t<state.refresh then return "locked" end
  state.moving=c.id
  state.refresh=t+.12
  state.stop=true
 elseif act=="hold" then
  if state.stop==false then return "locked" end
  state.stop=false
  state.moving=false
 elseif act=="route" then
  state.moving=false
  state.stop=true
 end
 return act,c
end
-- Observation history uses the latest snapshot at or before each lag.
function P.observe(history,f,h,units)
 local batch={}
 local near,low=math.huge,math.huge
 for _,u in ipairs(units) do
  local a=history[u.handle] or {}
  history[u.handle]=a
  local dx,dy=u.x-h.x,u.y-h.y
  local d=math.sqrt(dx*dx+dy*dy)
  local face=(dx*h.fx+dy*h.fy)/math.max(d,1e-9)
  local function diff(lag)
   for j=#a,1,-1 do
    local b=a[j]
    if f-b[1]>lag+2 then break end
    if f-b[1]>=lag then return math.max(0,b[2]-u.hp),b[3]-d end
   end
   return 0,0
  end
  local loss6,closing=diff(6)
  local loss15=diff(15)
  local loss30=diff(30)
  a[#a+1]={f,u.hp,d}
  while a[1][1]<f-32 do table.remove(a,1) end
  if d<=950 and u.hp>0 and u.mx>0 then
   local x={d,u.hp,u.mx,u.armor,u.reach,u.hp/u.mx,0,0,0,face,closing,loss6,loss15,loss30,
    h.damage,h.agi,math.min(3,math.max(0,h.age)),h.bat,h.axe,h.fury,h.treads,u.hp-h.damage}
   near=math.min(near,d)
   low=math.min(low,u.hp)
   batch[#batch+1]={x=x,id=u.id,unit=u.unit}
  end
 end
 for _,c in ipairs(batch) do c.x[7],c.x[8],c.x[9]=c.x[1]-near,c.x[2]-low,#batch end
 return batch
end
return P

