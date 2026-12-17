from unstick_turn import lab,put
put("local function act(z,t,h,units)", """local function stalledCreep(z,t,id,hp)
 local w=z.waitCreep
 if not w or w.id~=id or t-w.seen>.25 or hp<w.hp then
  z.waitCreep={id=id,hp=hp,start=t,seen=t}
  return false
 end
 w.seen=t w.hp=hp
 return t-w.start>=1.2
end
local function act(z,t,h,units)""")
put(' local id=target:entindex()\n if a[8]',""" local id=target:entindex()
 if z.dir==1 and not ready and not urgent and not focus[id] and close<=180 then
  if stalledCreep(z,t,id,target:GetHealth()) then
   z.waitCreep=nil ready=true
   z.breaks=(z.breaks or 0)+1
   print("BREAK "..t.." hp "..target:GetHealth().." cap "..lethal(h,target))
  end
 else z.waitCreep=nil end
 if a[8]""")
put('print("RESULT "..team[3].lh','print("RESULT breaks "..(team[3].breaks or 0).." kills "..team[3].lh')
lab.deploy('farm_finish',lab.s)
