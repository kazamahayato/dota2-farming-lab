from focus_build import Path,deploy,LuaRuntime
from hashlib import sha256
p=Path(__file__).with_name('finish_base.lua')
s=p.read_text(encoding='utf-8')
def put(x,y):
 global s
 assert s.count(x)==1,x
 s=s.replace(x,y)
helper="""local E={n=0,old=0,new=0,win=0,cd=0,diff=0,tries=0,carry=0,eta=0,wrong=0,early=0,earlyL=0,earlyN=0}
local function landing(z,a,origin)
 if not a.center then return a.p end
 local q=a.center
 local d=dist(q,origin)
 if d>1 then q=q+(origin-q)*(math.min(d,110)/d) end
 if side(z,q)<55 then return a.p end
 return q
end
"""
put('local function finish(z,t)',helper+'''local function finish(z,t)''')
put(' local tr=a.trace',''' if a.exit and a.lastKill and a.kind=="N" then
  local old,new=dist(a.lastKill,a.p),dist(a.lastKill,a.exit)
  E.n=E.n+1 E.old=E.old+old E.new=E.new+new
  if new<old then E.win=E.win+1 end
  if (a.estCD<.1)~=(a.lastCD<.1) then E.wrong=E.wrong+1 end
  E.eta=E.eta+math.abs(a.killTime-a.t-a.estTime)
  E.cd=E.cd+math.abs(a.estCD-a.lastCD)
 end
 local tr=a.trace''')
put('  recordGap(t)','''  if k=="N" and R.active and R.active.units[u:entindex()] then
   R.active.lastKill=p R.active.killTime=t
   R.active.lastCD=z.h:FindAbilityByName("antimage_blink"):GetCooldownTimeRemaining()
  end
  recordGap(t)''')
put('   local hit,lo,hi=0,0,0','''   local center=Vector(0,0,0)
   for _,u in ipairs(a.group) do center=center+u:GetAbsOrigin() end
   a.center=center*(1/a.size)
   local hit,lo,hi=0,0,0''')
put(' local beam={{p=p',''' local function search(useExit)
 local beam={{p=p''')
put('     local d=dist(a.p,v.p)','''     local endpoint=useExit and landing(z,a,v.p) or a.p
     local d=dist(a.p,v.p)''')
put('local value=R.V[stateKey(a.p,z.bf)]','local value=R.V[stateKey(endpoint,z.bf)]')
put('local nv={p=a.p,g=g','local nv={p=endpoint,g=g')
put('        candidates[#candidates+1]=nv','''        nv.exit=v.exit or endpoint nv.estTime=v.estTime or dt
        nv.estCD=v.estCD or math.max(0,nv.cd-dt)
        candidates[#candidates+1]=nv''')
put(' if not best then return targets[1],nil end',''' return best
 end
 local best=search(true)
 if not best then return targets[1],nil end
 local ref=search(false)
 if ref then
  E.tries=E.tries+1
  if ref.first~=best.first then E.diff=E.diff+1
  elseif ref.second~=best.second then E.carry=E.carry+1 end
 end
 best.first.exit=best.exit best.first.estTime=best.estTime best.first.estCD=best.estCD''')
put('if r.s>=830 and r.n>0','if r.s>=600 and r.n>0')

put('   print("FITTED "..X.order)','''   print("FITTED "..X.order)
   local n=math.max(1,E.n)
   print(string.format("EXIT n%d old%.0f new%.0f win%d cd%.2f",E.n,E.old/n,E.new/n,E.win,E.cd/n))
   print("SWITCH "..E.diff.." NEXT "..E.carry.." OF "..E.tries)
   print(string.format("TIME %.2f wrong %d",E.eta/n,E.wrong))
   print("EARLY "..base[1].." plus "..base[2].." kills "..E.earlyL.." and "..E.earlyN)
   print("CASH "..R.gold.." lane "..R.why[13].." wild "..R.why[14])''')
put('if t>=840 and not base then base=', 'if t>=840 and not base then E.earlyL=team[3].lh E.earlyN=team[3].wild base=')
if __name__=='__main__':deploy('farm_exit',s)
