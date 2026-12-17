local bag,shopGold,chosen,st,cour,g,lh,dn
local function place(x,y) FindClearSpaceForUnit(h,Vector(x,y,0),true) end
task("scene",function()
 h:SetGold(5000,false)
 for i=1,8 do h:HeroLevelUp(false) end
 return .4
end)
task("skill",function()
 local use={}
 for i=1,9 do
  local pool={}
  for n,_ in pairs(skills[i]) do
   local a=h:FindAbilityByName(n)
   if a and a:GetLevel()<a:GetMaxLevel() then table.insert(pool,n) end
  end
  -- Tie-break by lower existing level then name, independent of Lua hash order.
  table.sort(pool,function(x,y)
   local i1,i2=h:FindAbilityByName(x):GetLevel(),h:FindAbilityByName(y):GetLevel()
   return i1<i2 or i1==i2 and x<y
  end)
  local n=mode(pool,skills[i])
  local a=h:FindAbilityByName(n)
  local old=a:GetLevel()
  h:UpgradeAbility(a)
  assert(a:GetLevel()>old,n)
  use[#use+1]=n:sub(10,10)
 end
 note("skill",true,table.concat(use).." lvl "..h:GetLevel())
 shopGold=gold()
 bag=buy({"item_quelling_blade","item_magic_stick","item_slippers"})
 return .4
end)
task("shop",function()
 local a,s=inv(h,bag)
 note("shop",a and gold()<shopGold,bag.." slot "..s.." gold "..shopGold..">"..gold())
 buy({"item_tango"})
 cour=courier()
 if not cour then
 local cs=FindUnitsInRadius(2,pos(),nil,9999,DOTA_UNIT_TARGET_TEAM_FRIENDLY,DOTA_UNIT_TARGET_COURIER,DOTA_UNIT_TARGET_FLAG_INVULNERABLE,FIND_ANY_ORDER,false)
 cour=cs[1]
 end
 note("cour",cour~=nil)
 place(-3950,-4050)
 return .4
end)
local sendAt,loaded
task("away",function()
 shopGold=gold()
 chosen=buy({"item_boots","item_magic_stick"})
 sendAt=now()
 return .35
end)
task("stash",function()
 local a,j=inv(h,chosen)
 note("stash",j>=9 and j<=14 and gold()<shopGold,chosen.." slot "..j.." gold "..shopGold..">"..gold())
 cour=courier() or cour
 assert(cour,"no courier")
 local action=mode({"TransferItems","TakeStashAndTransferItems","TakeStashItems"},delivery)
 local ab=cour:FindAbilityByName("courier_take_stash_and_transfer_items")
 assert(action=="TakeStashAndTransferItems" and ab,action)
 submit(castOrders[action],ab,h,nil,cour)
 return .25
end)
task("load",function()
 if not cour then return end
 local a,j=inv(cour,chosen)
 if not a and now()-sendAt<3 then return .2,true end
 if a then loaded=now() end
 note("load",a,"slot "..j)
end)
local function test(kind,name,team)
 local t,targets,pred,count,clicked
 task(kind.."setup",function()
  submit(10)
  targets={spawn(name,Vector(115,0,0),team,23),spawn(name,Vector(-280,100,0),team,135)}
  return .08
 end)
 task(kind.."pick",function()
  lh,dn,g=h:GetLastHits(),h:GetDenies(),gold()
  local r,go
  pred,r,count,go=candidates()
  assert(r,"no candidate")
  t=r.unit
  clicked=t:GetHealth()
  if go==4 or pred==4 then submit(4,nil,t)
  elseif pred==3 and team~=2 then submit(3,nil,nil,pos(t))
  else error("model declined") end
  return .83
 end)
 task(kind,function()
  local l,d=h:GetLastHits()-lh,h:GetDenies()-dn
  local dead=t and (t:IsNull() or not t:IsAlive())
  local ok=dead and (team==2 and d==1 or team~=2 and l==1 and gold()-g>3)
  note(kind,ok,string.format("n%d hp%d policy%d L%d D%d G%+d",count or 0,clicked or 0,pred or 0,l,d,gold()-g))
  submit(10)
  for _,z in ipairs(targets) do if not z:IsNull() and z:IsAlive() then UTIL_Remove(z) end end
 end)
end
test("lane","npc_dota_creep_badguys_melee",3)
test("deny","npc_dota_creep_goodguys_melee",2)
test("camp","npc_dota_neutral_centaur_outrunner",4)
task("arrive",function()
 local a,j=inv(h,chosen)
 if not a then a,j=inv(h,"item_power_treads") end
 if (not a or j>=9) and cour and now()-sendAt<20 then return .4,true end
 note("arrive",loaded and a and j<6,string.format("slot %d dt %.2f %s",j,now()-sendAt,a and a:GetAbilityName() or "-"))
end)
local w,goal
local tread,stat,s0,slot,pre
local function stats() return string.format("%d/%d/%d",h:GetStrength(),h:GetAgility(),h:GetIntellect(false)) end
task("base",function()
 place(-7104,-6088)
 return .4
end)
task("build",function()
 buy({"item_gloves"})
 buy({"item_boots_of_elves"})
 return .5
end)
task("treads",function()
 tread,s0=inv(h,"item_power_treads")
 assert(tread,"no treads")
 stat=stats()
 assert(usage.PowerTreads>0)
 submit(castOrders.PowerTreads,tread)
 return .45
end)
task("toggle",function()
 note("treads",stat~=stats(),(stat or "-")..">"..stats())
 assert(tread,"no treads")
 for _,v in ipairs(slots) do if v[1]<6 and not h:GetItemInSlot(v[1]) then slot=v[1] break end end
 submit(19,tread,slot)
 return .3
end)
task("slot",function()
 local a,j=inv(h,"item_power_treads")
 note("slot",a and j==slot,tostring(s0)..">"..tostring(j))
 place(-3950,-4050)
 return .5
end)
task("move",function()
 st=pos()
 goal=direction(move,550)
 submit(1,nil,nil,goal)
 return .51
end)
task("cancel",function()
 pre=pos()
 submit(10)
 return .45
end)
task("hold",function()
 note("hold",dist(pre,st)>55 and dist(pre,pos())<35,string.format("walk %.1f after %.1f",dist(st,pre),dist(pre,pos())))
 st=pos()
 goal=direction(amove,300)
 submit(3,nil,nil,goal)
 return 1.3
end)
task("amove",function()
 note("amove",dist(st,pos())>60,string.format("%.1f",dist(st,pos())))
 submit(10)
end)
task("blink",function()
 w=h:FindAbilityByName("antimage_blink")
 st=pos()
 goal=direction(blink,800)
 submit(castOrders.Blink,w,nil,goal)
 return .85
end)
task("blinkEnd",function()
 note("blink",w:GetCooldownTimeRemaining()>0 and dist(st,pos())>100,string.format("moved %.1f err %.1f",dist(st,pos()),dist(pos(),goal)))
end)
local e,r,enemy,mp,tree,ch,a
task("shield",function()
 e=h:FindAbilityByName("antimage_counterspell")
 assert(usage.Counterspell>0 and e:IsFullyCastable())
 mp=h:GetMana()
 submit(castOrders.Counterspell,e)
 return .3
end)
task("shieldEnd",function()
 note("shield",e:GetCooldownTimeRemaining()>0 and h:GetMana()<mp,math.floor(mp-h:GetMana()))
 place(-3950,-4050)
 return .35
end)
task("enemy",function()
 enemy=spawn("npc_dota_neutral_centaur_khan",Vector(110,0,0),4,780)
 enemy:SetMana(0)
 return .45
end)
task("ultStart",function()
 assert(h:CanEntityBeSeenByMyTeam(enemy),"unseen")
 r=h:FindAbilityByName("antimage_mana_void")
 mp=h:GetMana()
 assert(usage.ManaVoid>0)
 submit(castOrders.ManaVoid,r,enemy)
 return 1
end)
task("ult",function()
 note("ultimate",r:GetCooldownTimeRemaining()>0 and h:GetMana()<mp,math.floor(mp-h:GetMana()))
 if enemy and not enemy:IsNull() then UTIL_Remove(enemy) end
 submit(10)
end)
local function treeTest(key,item,skill)
 task(key,function()
  a=inv(h,item)
  assert(a and usage[skill]>0,item)
  ch=a:GetCurrentCharges()
  if skill=="Tango" then h:SetHealth(h:GetMaxHealth()-175) end
  local d=1000
  tree=nil
  for _,u in ipairs(GridNav:GetAllTreesAroundPoint(pos(),800,true)) do
   if u:IsStanding() and dist(pos(),pos(u))<d then d=dist(pos(),pos(u)) tree=u end
  end
  assert(tree,"no tree")
  submit(castOrders[skill],a,GetTreeIdForEntityIndex(tree:entindex()))
  return 2.4
 end)
 task(key.."End",function()
  local cut=tree and (tree:IsNull() or not tree:IsStanding())
  local used=a and (a:IsNull() or a:GetCooldownTimeRemaining()>0 or a:GetCurrentCharges()<ch)
  note(key,cut and used,tostring(cut).." used "..tostring(used))
 end)
end
treeTest("quell","item_quelling_blade","QuellingBlade")
treeTest("tango","item_tango","Tango")
task("tp",function()
 place(-7104,-6088)
 return .5
end)
task("tpStart",function()
 st=pos()
 goal=direction(tp,99999)
 a=inv(h,"item_tpscroll")
 assert(a and usage.TeleportScroll>0)
 if not a:IsCooldownReady() then a:EndCooldown() end
 ch=a:GetCurrentCharges()
 submit(castOrders.TeleportScroll,a,nil,goal)
 return 4.7
end)
task("tpEnd",function()
 local b=inv(h,"item_tpscroll")
 note("tp",dist(st,pos())>2000 and (not b or b:GetCurrentCharges()<ch),string.format("moved %.1f err %.1f",dist(st,pos()),dist(pos(),goal)))
end)
local rune,drop
local secretStart,stick
task("secret",function()
 secretStart=pos(cour)
 local ab=cour:FindAbilityByName("courier_go_to_secretshop")
 assert(ab and delivery.GoToSecretShop>0)
 submit(castOrders.GoToSecretShop,ab,nil,nil,cour)
 return 2
end)
task("secretCheck",function()
 local diff=dist(pos(cour),secretStart)
 note("courMove",diff>150,math.floor(diff))
end)
task("stickSetup",function()
 place(-7104,-6088)
 return .35
end)
task("stickBuy",function()
 buy({"item_magic_stick"})
 return .4
end)
task("stickPrep",function()
 stick=inv(h,"item_magic_stick")
 assert(stick,"stick")
 place(-3950,-4050)
 stick:SetCurrentCharges(4)
 return .35
end)
task("stickUse",function()
 h:SetMana(120)
 mp=h:GetMana()
 submit(castOrders.MagicStick,stick)
 return .35
end)
task("stickUsed",function()
 note("stick",stick:GetCurrentCharges()==0 and h:GetMana()>mp+40,math.floor(h:GetMana()-mp))
end)
task("resourceSetup",function()
 place(-3950,-4050)
 return .4
end)
task("rune",function()
 rune=CreateRune(pos()+Vector(110,0,0),DOTA_RUNE_BOUNTY)
 g=gold()
 return .45
end)
task("pickupRune",function()
 assert(rune,"no rune")
 submit(pickup.CDOTA_Item_Rune,nil,rune)
 return 1.3
end)
task("runeEnd",function()
 note("rune",rune and rune:IsNull() and gold()-g>5,gold()-g)
end)
task("drop",function()
 local item=CreateItem("item_branches",h,h)
 drop=CreateItemOnPositionSync(pos()+Vector(110,0,0),item)
 return .35
end)
task("pickup",function()
 submit(pickup.CDOTA_Item_Physical,nil,drop)
 return 1.2
end)
task("pickupEnd",function()
 local it,j=inv(h,"item_branches")
 note("pickup",it and j>=0,j)
end)
-- Natural units only from here. Two evaluation objectives with a common controller.
local function waypoint(kind,sec)
 local best,score=nil,1e9
 for _,v in ipairs(waypoints) do
  if v[4]==0 and v[3]==kind then
   local weight=math.abs(v[5]-sec)
   if weight<score then best,score=v,weight end
  end
 end
 return Vector(best[1],best[2],0)
end
task("field",function()
 if GameRules:GetDOTATime(false,false)<61 then return .4,true end
 local p=waypoint(3,306)
 place(p.x,p.y)
 submit(10)
 ListenToGameEvent("entity_killed",function(k)
  if live and k.entindex_attacker==h:entindex() then
   local u=EntIndexToHScript(k.entindex_killed)
   if u and (u:GetTeamNumber()==4 and live.kind==3 or u:GetTeamNumber()==3 and live.kind==1) then
    live.k=live.k+1
    if live.id==k.entindex_killed and now()-live.issued<=1.3 then live.exact=live.exact+1 end
    out("killed "..u:GetUnitName().." at "..math.floor(pos().x)..","..math.floor(pos().y))
   end
  end
 end,nil)
 return .5
end)
local function field(k,seconds,ref)
 local key=k==3 and "wild" or "wave"
 task(key.."start",function()
  live={log={},kind=k,lh=h:GetLastHits(),money=gold(),t=now(),k=0,exact=0,m=0,a=0,am=0,b=0,n=0}
 end)
 task(key.."play",function()
  local z=live
  local dt=now()-z.t
  if h:GetHealth()/h:GetMaxHealth()<.55 or dt>seconds or (k==3 and z.k>0 and now()-z.last>2) then
   submit(10)
   note(key,z.exact>0 and h:GetLastHits()>z.lh,string.format("time %.1f LH %d G%+d kill %d aimed %d",dt,h:GetLastHits()-z.lh,gold()-z.money,z.k,z.exact))
   note(key.."cmd",z.a>0,string.format("attack %d move %d amove %d blink %d",z.a,z.m,z.am,z.b))
   local values=""
   for source,amount in pairs(z.log) do values=values.." "..source.."="..amount end
   note(key.."gold",values~="",values)
   live=nil
   return .4
  end
  local order,r,count,go=candidates(k)
  if r then
   z.last=now()
   if go==4 or order==4 then
    z.a=z.a+1
    z.id=r.unit:entindex()
    z.issued=now()
    submit(4,nil,r.unit)
    return .68,true
   end
   if order==3 or (k==3 and r.a[2]<190) then
    z.id=nil
    submit(3,nil,nil,pos(r.unit))
    z.am=z.am+1
    return .75,true
   end
   z.id=nil
   if r.a[2]>150 then
    submit(1,nil,nil,pos(r.unit))
    z.m=z.m+1
    return .25,true
   end
   submit(10)
   return .12,true
  end
  z.id=nil
  local dest=waypoint(k,ref+math.min(dt,23))
  local delta=dest-pos()
  if delta:Length2D()>860 and w:IsFullyCastable() then
   submit(castOrders.Blink,w,nil,pos()+delta:Normalized()*math.min(980,delta:Length2D()))
   z.b=z.b+1
   return .7,true
  end
  submit(1,nil,nil,dest)
  z.m=z.m+1
  return .5,true
 end)
end
field(3,22,306)
field(1,42,330)
local retreat,t0
task("leave",function()
 retreat=pos()
 t0=now()
 local base=Vector(-7104,-6088,0)
 local delta=base-retreat
 if w:IsFullyCastable() and delta:Length2D()>1000 then
  submit(castOrders.Blink,w,nil,retreat+delta:Normalized()*930)
  return .65
 end
end)
task("return",function()
 submit(1,nil,nil,Vector(-7104,-6088,0))
 return 2.2
end)
task("retreat",function()
 local home=Vector(-7104,-6088,0)
 local progress=dist(retreat,home)-dist(pos(),home)
 note("retreat",progress>100,math.floor(progress))
end)
