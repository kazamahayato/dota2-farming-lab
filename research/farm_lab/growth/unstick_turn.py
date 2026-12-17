from unstick_edge import lab,put
put('local function jammed(z,t,p,d)',"""local function contact(t,p)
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
local function jammed(z,t,p,d)""")
put('    z.h:Stop() z.h:SetAbsOrigin(protect(z,p))','    contact(t,p)\n    z.h:Stop() z.h:SetAbsOrigin(protect(z,p))')
put('  if objective and jammed',"""  if objective and rebound(z,t,p,dist(p,objective)) and escape(z,t,p,objective) then
   rescue.redirect=(rescue.redirect or 0)+1
   rescue.repeatUntil=nil
   return
  end
  if objective and jammed""")
put('   showRescue()',"""   print("REPEAT "..(rescue.repeats or 0).." TURN "..(rescue.redirect or 0))
   showRescue()""")
put('   summary()',"""   summary()
   print("RESULT "..team[3].lh.." "..team[3].wild.." repeat "..(rescue.repeats or 0).." turn "..(rescue.redirect or 0))""")
lab.deploy('farm_turn',lab.s)
