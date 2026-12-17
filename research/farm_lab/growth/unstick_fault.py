from unstick_build import lab,put
# Local exercise only. Simulate a dropped move command, normal escape order must get through.
put('local function send(z,a)', '''local fault={}
local function send(z,a)
 if z.dir==1 and a.OrderType==1 and z.mode=="go" and a.Position then
  local t=now()
  if t>=865 and not fault.t and dist(a.Position,z.h:GetAbsOrigin())>950 then
   fault.t=t fault.p=z.h:GetAbsOrigin() fault.n=0 z.h:Stop()
  end
  if fault.t and t-fault.t<4 and not fault.done then
   fault.n=fault.n+1 return
  end
 end''')
put(' r.events[#r.events+1]=', ' if fault.t and not fault.done then fault.done=t end\n r.events[#r.events+1]=')
put('   showRescue()', '''   if fault.t then print(string.format("INJECT %.1f %.0f %.0f drops %d fix %.1f",fault.t,fault.p.x,fault.p.y,fault.n,fault.done or 0)) end
   showRescue()''')
lab.deploy("farm_unstick_test",lab.s)

