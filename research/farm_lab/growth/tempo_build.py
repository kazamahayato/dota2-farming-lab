import exit_build as base
from exit_build import put,deploy,Path
import sys
live='--live' in sys.argv
helper=Path(__file__).with_name('tempo.lua').read_text().replace('ENABLE',str(live).lower())
put('local function finish(z,t)',helper+'\nlocal function finish(z,t)')
put(' local tr=a.trace',' scoreTempo(a,z)\n local tr=a.trace')
put('   R.active.lastKill=p','   R.active.matched=(R.active.matched or 0)+1\n   R.active.lastKill=p')
put('   track(z,victim,false)','''   if z.dir==1 and victim and victim:GetTeamNumber()==4 and R.active and R.active.newSec and R.active.units[victim:entindex()] and a.damage>0 then
    local r=R.active
    r.hitAt=r.hitAt or now()
    if a.entindex_inflictor_const and a.entindex_inflictor_const>0 then
     local item=EntIndexToHScript(a.entindex_inflictor_const)
     if item and not item:IsNull() and item:GetAbilityName()=="item_bfury" then r.cleave=(r.cleave or 0)+1 end
    end
   end
   track(z,victim,false)''')
put(' local laneSeen=false',''' local laneSeen=false
 local raw=z.h:GetAverageTrueAttackDamage(nil)
 local ok,interval=pcall(function() return z.h:GetSecondsPerAttack(false) end)
 if not ok or not interval or interval<=0 then interval=z.bf and .69 or .84 T.api=T.api+1 end''')
put('   a.center=center*(1/a.size)','   a.center=center*(1/a.size)\n   predictCamp(z,a,interval,raw)')
put('local function search(useExit)','local function search(timed)\n local useExit=true')
put('       local dt=start+a.sec','       local duration=timed and a.newSec or a.sec\n       local dt=start+duration')
put('(horizon-start)/math.max(.2,a.sec)','(horizon-start)/math.max(.2,duration)')
put(' local best=search(true)',' local best=search(enableTempo)')
put(' local ref=search(false)',' local ref=search(not enableTempo)')
put('   print("FITTED "..X.order)','   timeReport()\n   print("FITTED "..X.order)')
put('   updateRescue(p,t) traceMovement(z,t,p)','''   local a=R.active
   if a and a.newSec and not a.arrived and not a.hitAt then
    for _,u in ipairs(a.group) do
     if living(u) and dist(p,u:GetAbsOrigin())<=200 then a.arrived=t break end
    end
   end
   updateRescue(p,t) traceMovement(z,t,p)''')
put(' R.active=first',''' if first.newSec then
  first.original={} first.origKills=0 first.extra=0
  for _,u in ipairs(first.group) do first.original[u:entindex()]=u end
 end
 R.active=first''')
put('   R.active.lastKill=p','''   local b=R.active
   if b.original then
    if b.original[u:entindex()]==u then
     b.origKills=b.origKills+1 b.origTime=t
    else b.extra=b.extra+1 end
   end
   R.active.lastKill=p''')
s=base.s
if __name__=='__main__':deploy('farm_timed' if live else 'farm_timing',s)

