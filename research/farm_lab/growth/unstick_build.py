from stuck_probe import lab,put
put('local function choose(z,t,list,p)',lab.read('unstick.lua')+'\nlocal function choose(z,t,list,p)')
put('  if t-active.progress>=10 then dry.retries=', '  if t-active.progress>=10 then failed(found,t) dry.retries=')
put(' local first,second=route(z,t,p,targets,ab)', ''' if #rescue.fail>0 then
  local alternatives={}
  for _,candidate in ipairs(targets) do
   if not avoid(candidate,t) then alternatives[#alternatives+1]=candidate end
  end
  if #alternatives>0 and #alternatives<#targets then
   rescue.blocked=rescue.blocked+1 targets=alternatives
  end
 end
 local first,second=route(z,t,p,targets,ab)''')
put('  recordGap(t)','''  for _,e in ipairs(rescue.events) do if not e.next then e.next=t-e.t end end
  recordGap(t)''')
put('   traceMovement(z,t,p)','   updateRescue(p,t) traceMovement(z,t,p)')
put(' if z.dir==1 and observe(z,t,p,list) then return end',''' if z.dir==1 and observe(z,t,p,list) then rescue.anchor=nil return end
 if z.dir==1 and t<(rescue.wait or 0) then return end''')
put(' if mode=="go" and (z.dir<0', ''' if z.dir==1 then
  local objective=mode=="go" and dest or (mode=="camp" and target and target:GetAbsOrigin() or (creep and creep:GetAbsOrigin()))
  if objective and jammed(z,t,p,dist(p,objective)) and escape(z,t,p,objective) then return end
 end
 if mode=="go" and (z.dir<0''')
put('   summary()', '   showRescue()\n   summary()')
put('  team[2]={h=bot', '''  for _,hero in ipairs({bot,getH()}) do
   hero:AddNewModifier(hero,nil,"modifier_invulnerable",{})
   hero:SetIdleAcquire(false)
  end
  team[2]={h=bot''')
if __name__=='__main__':lab.deploy("farm_unstick",lab.s)

