from free_build import s
from focus_build import deploy
def patch(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
patch('local function finish(z,t)','''local cal={N={},L={},w={}}
local function finish(z,t)''')
patch(' local g=R.gold-a.g',''' local g=R.gold-a.g
 if a.key:sub(1,1)=="B" and a.estTime then
  local c=cal[a.kind]
  c.n=(c.n or 0)+1
  c.p=(c.p or 0)+(a.calGain or a.gain)
  c.g=(c.g or 0)+g
  c.pt=(c.pt or 0)+a.estTime
  c.dt=(c.dt or 0)+dt
  c.err=(c.err or 0)+math.abs(a.estTime-dt)
  c.ge=(c.ge or 0)+math.abs((a.calGain or a.gain)-g)
 end''')
patch('local horizon=math.min(60,1200-t)','local horizon=math.min(40,1200-t)')
patch('        candidates[#candidates+1]=nv','''        nv.calGain=v.calGain or gain
        candidates[#candidates+1]=nv''')
patch(' best.first.exit=best.exit',''' best.first.calGain=best.calGain
 if z.bf and not cal.pending and t<=1160 then
  cal.pending={t=t,p=best.g,g=R.gold}
 end
 best.first.exit=best.exit''')
patch(' for i=2,3 do progress(team[i],t) end',''' local w=cal.pending
 if w and t>=w.t+40 then
  cal.w[#cal.w+1]=string.format("%.0f/%.0f/%d",w.t,w.p,R.gold-w.g)
  cal.pending=nil
 end
 for i=2,3 do progress(team[i],t) end''')
patch('   print("DUO DONE speed','''   for _,k in ipairs({"N","L"}) do
    local c=cal[k]
    if c.n then print(string.format("CAL %s %d gold %.1f %d time %.2f %.2f abs %.1f %.2f",k,c.n,c.p,c.g,c.pt,c.dt,c.ge,c.err)) end
   end
   for i,row in ipairs(cal.w) do print("C40    "..row) end
   timeReport()
   print("DUO DONE speed''')
deploy('farm_cal40',s)

