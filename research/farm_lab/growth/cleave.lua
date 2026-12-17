local function lethal(h,u)
 local dmg=math.max(1,h:GetAverageTrueAttackDamage(nil)-3)
 local armor=u:GetPhysicalArmorValue(false)
 local resist=.06*armor/(1+.06*math.abs(armor))
 return math.floor((dmg+5)*(1-resist))
end
local function cone(z,u,p,units,focus)
 if not z.bf then return 0,0 end
 local q=u:GetAbsOrigin()
 local dx,dy=q.x-p.x,q.y-p.y
 local len=math.max(1,math.sqrt(dx*dx+dy*dy))
 dx=dx/len dy=dy/len
 local extra,kills=0,0
 for _,v in ipairs(units) do
  local w=v.u
  if w~=u and living(w) and w:GetTeamNumber()~=z.h:GetTeamNumber() then
   local a=w:GetAbsOrigin()-q
   local along=a.x*dx+a.y*dy
   if along>=-40 and along<=570 and math.abs(a.x*dy-a.y*dx)<145+.32*along then
    local hp=w:GetHealth()
    local hit=math.floor(.38*lethal(z.h,w))
    if hp<=hit then extra=extra+220 kills=kills+1
    elseif hp<=hit+40 and (focus[w:entindex()] or 0)>0 then extra=extra-145
    else extra=extra+math.min(hit,70) end
   end
  end
 end
 return extra,kills
end

