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
 local len=blink and math.min(H.range or 960,math.max(450,dist(p,goal)-135)) or 360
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
  local e=rescue.events[i]
  print(string.format("FIX %.1f %s %s at %.0f %.0f aim %.0f %.0f moved %.0f next %.1f",e.t,e.id,e.jump and "B" or "W",e.p.x,e.p.y,e.q.x,e.q.y,e.shift or -1,e.next or -1))
 end
end
