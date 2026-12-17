from focus_build import *
s=read('stack_game.lua')
def patch(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
patch('local function plan(z,t,list)',focus+'\nlocal function plan(z,t,list)')
patch('   audit(z,EntIndexToHScript(a.entindex_victim_const),false)','''   local victim=EntIndexToHScript(a.entindex_victim_const)
   if z.dir==1 and z.bf and victim and victim:GetTeamNumber()==4 then
    local at=now()
    if not z.focusHit or at-z.focusHit>.15 then
     z.focusHit=at z.focusCount=(z.focusCount or 0)+1
    end
   end
   audit(z,victim,false)''')
patch(' if mode=="camp" then\n  if target~=z.target', ''' if mode=="camp" then
  if z.dir==1 and z.bf and selected then
   local candidates={}
   for _,u in ipairs(list) do
    if neutral(u) and visible[u:entindex()] and selected.units[u:entindex()] and side(z,u:GetAbsOrigin())>=0 and dist(u:GetAbsOrigin(),wild:GetAbsOrigin())<=600 then
     candidates[#candidates+1]=u
    end
   end
   if #candidates>=2 then
    local bestUnit=focusPick(z,t,candidates,wild)
    if bestUnit~=wild and bestUnit~=z.target then z.changed=(z.changed or 0)+1 end
    target=bestUnit
   end
  end
  if target~=z.target''')
patch('   print("DUO DONE','''   print("FOCUS changes "..(f.changed or 0).." swings "..(f.focusCount or 0))
   print("DUO DONE''')
deploy('farm_focus',s)
(b/'focus_game.lua').write_text(s,encoding='ascii')
