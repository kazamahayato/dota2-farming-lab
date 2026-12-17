import legs_long_trace as base
lab=base.lab
put=lab.put
put('local opp={}','')
put('local function observe(z,t,p,list)','local opp={}\n'+lab.read('expiry.lua')+'\nlocal function observe(z,t,p,list)\n sense(t,list)')
put(' end\n local opts={}', '  if a.kind=="L" and top(a.group[1]:GetAbsOrigin()) then deadlines(a,t) end\n end\n local opts={}')
put('        if a.kind=="L" then factor=', '        if a.dead then factor=remaining(a,start) dt=start+a.sec*math.max(.15,factor)\n        elseif a.kind=="L" then factor=')
put('  opportunities(u,z,now())','  opportunities(u,z,now())\n  if u:GetTeamNumber()==2 and lane(u) then calibrate(u,z,now()) end')
put('   showlegs()', '   showlegs()\n   summary()')
lab.deploy('farm_expiry',lab.s)
