local function mirror(z,t)
 local ix=math.floor((t-1738.69)*2)
 if steps.frame~=ix then
  steps.frame=ix
  for _,a in ipairs(waves) do
   local r=a[6][ix]
   if r and not a.done then
    local p=GetGroundPosition(Vector(r[1],r[2],0),nil)
    if not a.u then
     local v=assert(CreateUnitByName(a[1],p,false,nil,nil,a[2]),a[1])
     steps.lanes=(steps.lanes or 0)+1
     a.u=v v:SetBaseMaxHealth(a[3]) v:SetMaxHealth(a[3]) v:SetHealth(r[3])
     v:SetMinimumGoldBounty(a[4]) v:SetMaximumGoldBounty(a[5])
     v:AddNewModifier(v,nil,"modifier_stunned",{})
    end
    local v=a.u
    if living(v) then
     v:SetAbsOrigin(p) v:SetHealth(math.max(1,math.min(v:GetHealth(),r[3])))
     if dist(z.h:GetAbsOrigin(),p)<1250 then
      a.done=true v:RemoveModifierByName("modifier_stunned")
      steps.released=(steps.released or 0)+1
      v:MoveToPositionAggressive(Vector(a[2]==2 and 3000 or -6200,a[2]==2 and 6100 or 3100,0))
     end
    else a.done=true end
   elseif not r and a.u and not a.done then
    if living(a.u) then UTIL_Remove(a.u) end
    a.done=true
   end
  end
 end
 for _,minute in ipairs({1740,1800}) do
  if t>=minute-1 and t<minute-.15 then
   steps.old={}
   for _,v in ipairs(world()) do if v:GetTeamNumber()==4 then steps.old[v:entindex()]=v end end
  elseif t>=minute+.25 and not steps[minute] then
   steps[minute]=true
   local list=world()
   local remove={}
   for _,a in ipairs(renew) do
    if a[1]==minute then
     local p=GetGroundPosition(Vector(a[3],a[4],0),nil)
     local hit=false
     for _,v in ipairs(list) do
      if v:GetTeamNumber()==4 and steps.old[v:entindex()]~=v and dist(v:GetAbsOrigin(),p)<610 and v:GetUnitName():find("^npc_dota_neutral_") and not v:GetUnitName():find("split") then
       remove[v:entindex()]=v hit=true
      end
     end
     if hit then
      local v=CreateUnitByName(a[2],p,false,nil,nil,4)
      v:SetBaseMaxHealth(a[6]) v:SetMaxHealth(a[6]) v:SetHealth(a[5])
      v:SetMinimumGoldBounty(a[7]) v:SetMaximumGoldBounty(a[8])
      steps.spawn=(steps.spawn or 0)+1
     end
    end
   end
   for _,v in pairs(remove) do UTIL_Remove(v) end
  end
 end
 steps.split=steps.split or {}
 if t>=1766+#steps.split*30 then steps.split[#steps.split+1]=R.gold end
end
