from expiry_trace import lab,put
put("local function traceMovement(z,t,p)", """dry.gaps={}
local function recordGap(t)
 local g={t=t,d=t-dry.last}
 dry.last=t
 dry.gaps[#dry.gaps+1]=g
end
local function traceMovement(z,t,p)""")
put("  r.n=r.n+1 r.f=r.f or t","  recordGap(t)\n  r.n=r.n+1 r.f=r.f or t")
put("   summary()", """   recordGap(1200)
   table.sort(dry.gaps,function(a,b) return a.d>b.d end)
   for i=1,math.min(3,#dry.gaps) do
    local g=dry.gaps[i]
    print(string.format("GAP %.1f to %.1f length %.1f",g.t-g.d,g.t,g.d))
   end
   print("RETRIES "..(dry.retries or 0).."  DRY "..#dry.rows)
   summary()""")
put("  if t-active.progress<10 then","  if t-active.progress>=10 then dry.retries=(dry.retries or 0)+1 end\n  if t-active.progress<10 then")
put("tr.stall,(z.blinks or 0)-tr.casts,tostring(z.mode)","tr.stall,(z.blinks or 0)-tr.casts,tostring(z.mode)..' mana'..math.floor(z.h:GetMana())")
if __name__=='__main__':lab.deploy('farm_probe',lab.s)
