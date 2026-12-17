from tempo_build import s,deploy
def put(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
s=s.replace('local enableTempo=false','local enableTempo=true')
put('local function finish(z,t)', '''local F={checks=0,leave=0,paid=0,coins=0,remain=0,short=0,casts=0,near=0}
local function finish(z,t)''')
put(' local g=R.gold-a.g',''' local g=R.gold-a.g
 if a.divert then
  local earned=(R.why[13] or 0)-a.divert
  F.coins=F.coins+earned
  if earned>0 then F.paid=F.paid+1 end
 end''')
put(' if a.exit and a.lastKill',' if not a.partial and a.exit and a.lastKill')
put('\n scoreTempo(a,z)','\n if not a.partial then scoreTempo(a,z) end')
put('if t<1200 and dt>.05 then','if not a.partial and t<1200 and dt>.05 then')
put('r.hitAt=r.hitAt or now()','r.hitAt=r.hitAt or now() r.review=true')
put('local function route(z,t,p,targets,ab)','local function route(z,t,p,targets,ab,stay)')
put('if not v.used[key] and','if (not stay or depth>1 or a==stay or a.kind=="L") and not v.used[key] and')
put('if not best then return targets[1],nil end','if not best then return stay or targets[1],nil end')
i=s.index(' local ref=search(not enableTempo)')
s=s[:i]+''' if stay and best.first==stay then return stay,nil end
'''+s[s.index(' best.first.exit=',i):]
put(' local active=R.active',' local active=R.active\n local review,hasLane')
put('   local birth=k==','   if k=="L" then hasLane=true end\n   local birth=k==')
put('   active.units=found.units\n   return found','''   active.units=found.units
   if active.kind~="N" or not active.hitAt or not hasLane or not active.review then return found end
   active.review=false review=found F.checks=F.checks+1''')
put(' finish(z,t)\n if #targets',' if not review then finish(z,t) end\n if #targets')
put(' if #rescue.fail>0 then',' if not review and #rescue.fail>0 then')
put(' local first,second=route(z,t,p,targets,ab)',''' local first,second=route(z,t,p,targets,ab,review)
 if review then
  if first==review then return found end
  active.partial=true F.leave=F.leave+1 F.remain=F.remain+found.size
  first.divert=R.why[13] or 0
  finish(z,t)
  z.h:Stop() z.id=nil z.target=nil z.lastOrder=nil z.mode=nil
 end''')
put(' return math.max(0,d-140-(ready and d>820 and 840 or 0))/335+(ready and d>820 and .35 or 0)',' local walk=math.max(0,d-140)/335\n return ready and math.min(walk,.35+math.max(0,d-140-840)/335) or walk')
put('if not blink or d-untilReady*335>820 then','do')
put('elseif cd<.1 and a.d>820 then','elseif cd<.1 then')
put('if H.cd and cd>H.cd+1 then H.actual=H.actual+1 end','''if H.cd and cd>H.cd+1 then
  H.actual=H.actual+1
  if F.order and t-F.order<1.5 then
   F.casts=F.casts+1
   if F.distance<=820 then F.short=F.short+1 end
   if F.goal<=820 then F.near=F.near+1 end
  end
  F.order=nil
 end''')
put(' if mode=="go" and (z.dir<0 or (R.active and R.active.useBlink)) and dist(p,dest)>820 and t-(z.blink or -5)>1 then',''' if z.dir==1 and R.active and R.active.useBlink then
  if mode=="camp" then dest=target:GetAbsOrigin() elseif mode=="line" and creep then dest=creep:GetAbsOrigin() end
 end
 if dest and ((z.dir<0 and mode=="go" and dist(p,dest)>820) or
    (z.dir==1 and R.active and R.active.useBlink and dist(p,dest)>0)) and t-(z.blink or -5)>1 then''')
put('or 960,dist(p,dest)-140)','or 960,z.dir==1 and math.max(dist(p,dest)-140,dist(p,dest)*.5) or dist(p,dest)-140)')
put('if z.dir==1 then R.active.useBlink=false end' ,'if z.dir==1 then R.active.useBlink=false F.order=t F.distance=dist(p,point) F.goal=dist(p,dest) end')
put('math.max(450,dist(p,goal)-135)','math.max(0,dist(p,goal)-135)')
put('   print("SWITCH "..E.diff.." NEXT "..E.carry.." OF "..E.tries)','''   print(string.format("FREE checks %d leave %d paid %d coins %d left %d",F.checks,F.leave,F.paid,F.coins,F.remain))
   print(string.format("JUMP actual %d short %d near %d",F.casts,F.short,F.near))''')
if __name__=='__main__':
    from lupa import LuaRuntime
    LuaRuntime().compile(s)
    deploy('farm_free',s)
