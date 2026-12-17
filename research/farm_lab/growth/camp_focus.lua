-- Five attacks, current camp only. hp and damage are post-armor estimates.
local function focusSearch(a,current)
 local n=#a
 local beam={{hp={},cost=0,last=current}}
 for i,v in ipairs(a) do beam[1].hp[i]=v.hp end
 for depth=1,5 do
  local nexts={}
  for _,s in ipairs(beam) do
   for i,v in ipairs(a) do
    if s.hp[i]>0 then
     local switch=s.last and s.last~=i
     local cost=s.cost+(switch and .035 or 0)
     if depth==1 then cost=cost+math.max(0,v.d-185)/255 end
     local remain,maxhit,alive=0,0,0
     local hp={}
     for j,w in ipairs(a) do
      local damage=i==j and w.main or w.splash*v.cover[j]
      hp[j]=math.max(0,s.hp[j]-damage)
      if hp[j]>0 then
       local hits=hp[j]/w.main
       remain=remain+hits
       maxhit=math.max(maxhit,hits)
       alive=alive+1
      end
     end
     local score=cost+.57*maxhit+.43*remain+.09*math.ceil(maxhit)
     nexts[#nexts+1]={first=s.first or i,hp=hp,last=i,cost=cost,score=score,done=alive==0}
    end
   end
  end
  table.sort(nexts,function(x,y) if x.score==y.score then return x.first<y.first end return x.score<y.score end)
  if #nexts==0 then return 1 end
  if nexts[1].done or depth==5 then return nexts[1].first end
  beam={}
  for k=1,math.min(12,#nexts) do beam[k]=nexts[k] end
 end
end
local function focusPick(z,t,list,nearest)
 local h=z.h
 local p=h:GetAbsOrigin()
 local a,current={},nil
 local raw=h:GetAverageTrueAttackDamage(nil)
 for _,u in ipairs(list) do
  local q=u:GetAbsOrigin()
  local d=dist(p,q)
  if d<800 then
   local armor=u:GetPhysicalArmorValue(false)
   local scale=1-.06*armor/(1+.06*math.abs(armor))
   local main=(raw+10+math.min(40,u:GetMana()*.5))*scale
   a[#a+1]={u=u,q=q,d=d,hp=u:GetHealth(),main=main,splash=raw*.48*scale,cover={}}
   if u==z.target then current=#a end
  end
 end
 if #a<2 or #a>7 then return nearest end
 if current and z.focusLock and t-z.focusLock<1.05 and (z.focusHit or 0)<=z.focusLock then return z.target end
 if current and z.focusCalc and (z.focusHit or 0)<=z.focusCalc and t-z.focusCalc<.95 then return z.target end
 z.focusCalc=t
 for i,v in ipairs(a) do
  local dx,dy=v.q.x-p.x,v.q.y-p.y
  for j,w in ipairs(a) do
   local rx,ry=w.q.x-v.q.x,w.q.y-v.q.y
   local proj=(rx*dx+ry*dy)/math.max(v.d,1)
   local lateral=math.abs(rx*dy-ry*dx)/math.max(v.d,1)
   v.cover[j]=(proj>=-105 and proj<600 and lateral<155+.32*math.max(proj,0)) and 1 or .15
  end
 end
 local target=a[focusSearch(a,current)].u
 if target~=z.target then z.focusLock=t end
 return target
end
