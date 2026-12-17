"""Separate diagnostic build, with the same reward and actions as farm_survive."""
from expiry_live import lab,put
put('local function finish(z,t)', '''local dry={rows={},last=600,peak=0}
local function traceMovement(z,t,p)
 local a=R.active
 if not a then return end
 local row=a.trace
 if not row then
  row={p=p,x=p.x,y=p.y,moved=0,peak=0,last=t,still=0,stall=0,casts=z.blinks or 0,orders=z.orders or 0}
  a.trace=row
 end
 local d=dist(p,row.p)
 row.moved=row.moved+d
 row.peak=math.max(row.peak,dist(p,Vector(row.x,row.y,0)))
 if d<1 then row.still=row.still+t-row.last else row.still=0 end
 row.stall=math.max(row.stall,row.still)
 row.last=t row.p=p
end
local function finish(z,t)''')
put(' local g=R.gold-a.g',''' local g=R.gold-a.g
 local tr=a.trace
 if tr and g==0 and dt>=3 then
  local p=z.h:GetAbsOrigin()
  dry.rows[#dry.rows+1]=string.format("DRY %.1f %.1f %s %.0f %.0f %.0f %.0f walk%.0f still%.1f blink%d %s",
   a.t,t,a.id,tr.x,tr.y,p.x,p.y,tr.moved,tr.stall,(z.blinks or 0)-tr.casts,tostring(z.mode))
 end''')
put('   edge=math.min(edge,side(z,p))','   traceMovement(z,t,p)\n   edge=math.min(edge,side(z,p))')
put('   summary()', '''   for j=math.max(1,#dry.rows-11),#dry.rows do print(dry.rows[j]) end
   summary()''')
lab.deploy('farm_expiry_trace',lab.s)
