from focus_build import *
s=read('focus_game.lua')
def put(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
put('local function hook(gm)',r'''
local visits,base={},nil
local function track(z,u,kill)
 if not z or z.dir~=1 or not u or u:IsNull() then return end
 local k=u:GetTeamNumber()==4 and "N" or (lane(u) and u:GetTeamNumber()==2 and "L" or nil)
 if not k then return end
 local t,p=now(),z.h:GetAbsOrigin()
 local r=visits[#visits]
 if not r or r.k~=k or t-r.e>(k=="L" and 5 or 3) or dist(p,r.p)>(k=="L" and 1150 or 850) then
  r={k=k,s=t,p=p,n=0,b=H.actual,h=H.stack}
  visits[#visits+1]=r
 end
 r.e=t
 if kill then
  r.n=r.n+1 r.f=r.f or t r.l=t r.q=p r.c=H.actual
 end
end
local function showlegs()
 local line="" local prev
 for _,r in ipairs(visits) do
  if r.s>=830 and r.n>0 then
   line=line..string.format(" %s%.0f/%.0f/%.0f/%d/%.0f/%.0f/%.0f/%d/%d",r.k,r.s*10,r.f*10,r.l*10,r.n,r.p.x/10,r.p.y/10,prev and dist(prev.q,r.p) or 0,prev and r.b-prev.c or 0,r.h)
   if #line>41 then print(line) line="" end
   prev=r
  end
 end
 print(line)
 print(string.format("POST %d %d BL %d %d stack %d %d missed %d", (R.why[13] or 0)-base[1],(R.why[14] or 0)-base[2],H.casts,H.actual,H.stack,H.ok,H.missed or 0))
end
local function hook(gm)''')
put('   audit(z,victim,false)','   track(z,victim,false)\n   audit(z,victim,false)')
put('  local z=heroes[e.entindex_attacker]','  local z=heroes[e.entindex_attacker]\n  track(z,u,true)')
put(' for i=2,3 do progress(team[i],t) end',' if t>=840 and not base then base={R.why[13] or 0,R.why[14] or 0} end\n for i=2,3 do progress(team[i],t) end')
put('   print("DUO DONE','   showlegs()\n   print("DUO DONE')
put(' a.useBlink=best.blink',' a.counter=H a.initial=H.actual a.planned=best.blink\n a.useBlink=best.blink')
put(' local value=R.V[a.origin] or 0',' if a.planned and a.initial==a.counter.actual then a.counter.missed=(a.counter.missed or 0)+1 end\n local value=R.V[a.origin] or 0')
deploy('farm_legs',s)
