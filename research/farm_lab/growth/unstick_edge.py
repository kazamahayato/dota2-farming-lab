from unstick_build import lab,put
put('local edge=1e6', '''local edge=1e6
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
end''')
put('   if side(z,p)>=0 and side(z,p)<55 then','   if side(z,p)>95 and side(z,p)<350 and openPoint(p) then rim.prior=p end\n   if side(z,p)>=0 and side(z,p)<55 then')
put('    z.h:Stop() z.h:SetAbsOrigin(safe(z,p))','    z.h:Stop() z.h:SetAbsOrigin(protect(z,p))')
put('   showRescue()', '   showRescue()\n   local ok,reason=pcall(reportEdge) if not ok then print(tostring(reason)) end')
put(' if z.dir==1 and observe(z,t,p,list) then rescue.anchor=nil return end',''' if z.dir==1 then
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
 if z.dir==1 and observe(z,t,p,list) then rescue.anchor=nil return end''')
put('  local e=rescue.events[i]', '  local e=rescue.events[i] if e.result then print(e.result) end')
lab.deploy('farm_edge',lab.s)
