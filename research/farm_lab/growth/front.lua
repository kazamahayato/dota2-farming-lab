local function forecast(t,list)
 local left,right,li,ri
 for _,u in ipairs(list) do
  if living(u) and lane(u) then
   local q=u:GetAbsOrigin()
   if (q.x< -5200 and q.y> -4700) or (q.y>4850 and q.x<4300) then
    local d,s=1300*1300,nil
    for _,r in ipairs(road) do
     local ds=(r[1]-q.x)^2+(r[2]-q.y)^2
     if ds<d then d=ds s=r[3] end
    end
    if s then
     if u:GetTeamNumber()==2 and (not left or s>left) then left=s li=u:entindex() end
     if u:GetTeamNumber()==3 and (not right or s<right) then right=s ri=u:entindex() end
    end
   end
  end
 end
 local span=road[#road][3]
 local lag=(30-t%30)*325
 left=left or -lag
 right=right or span+lag
 local best,pt=1e9,nil
 for _,r in ipairs(road) do
  local d=math.abs(r[3]-(left+right)/2)
  if d<best then best=d pt=Vector(r[1],r[2],0) end
 end
 H.meet=pt H.eta=math.max(0,(right-left-500)/650)
 H.front=li
 H.other=ri
end
