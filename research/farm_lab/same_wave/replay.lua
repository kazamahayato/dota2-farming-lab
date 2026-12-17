local function dispatch(z,s,t)
 local elapsed=t-z.t
 while s.cmd[z.i] and s.cmd[z.i][1]<=elapsed+.0003 do
  local c=s.cmd[z.i]
  z.i=z.i+1
  local a={UnitIndex=h:entindex(),OrderType=c[2],Queue=0}
  if c[2]==4 or c[2]==2 then
   local u=units[c[3]].u
   if not u:IsNull() and u:IsAlive() then
    a.TargetIndex=u:entindex()
   else
    z.skip=z.skip+1
    a=nil
   end
  elseif c[2]==1 or c[2]==3 then
   a.Position=xy({c[4],c[5]})
  end
  if a then ExecuteOrderFromTable(a) end
 end
 if elapsed>=s.sec-.001 and not z.cut then
  z.cut=h:GetLastHits()-z.lh
  z.cd=z.dead
  z.off=(h:GetAbsOrigin()-xy(s.finish)):Length2D()
  h:Stop()
 end
end
