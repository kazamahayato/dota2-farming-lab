local queue={
 {1000,"item_broadsword"}, {400,"item_recipe_bfury"},
 {150,"item_recipe_magic_wand"}, {450,"item_boots_of_elves"},
 {1000,"item_blade_of_alacrity"}, {550,"item_recipe_yasha"}
}
local function inv(u,name)
 for i=0,8 do
  local a=u:GetItemInSlot(i)
  if a and a:GetAbilityName()==name then return a,i end
 end
end
local function funds(z) return PlayerResource:GetGold(z.pid)+z.spent-z.passive end
local function beginGrowth(z)
 z.h:SetGold(86,true) z.h:SetGold(223,false)
 z.passive=0 z.spent=0 z.index=1 z.pack={}
 z.pre={0,0,0} z.splash=0 z.sidekills=0 z.multi=0 z.choices=0
 z.start=funds(z) z.prev=z.start
 assert(z.start==309,"starting funds")
end
local function progress(z,t)
 local h=z.h
 local pass=math.floor(math.min(600,t-600)*88/60)
 if pass>z.passive then
  local before=PlayerResource:GetGold(z.pid)
  h:ModifyGold(pass-z.passive,true,DOTA_ModifyGold_Unspecified or 0)
  assert(PlayerResource:GetGold(z.pid)-before==pass-z.passive,"passive")
  z.passive=pass
 end
 if t>=1200 then return end
 if h:GetAbilityPoints()>0 and t>(z.train or 0) then
  z.train=t+.5
  for _,k in ipairs({"blink","mana_break","counterspell","mana_void"}) do
   local a=h:FindAbilityByName("antimage_"..k)
   if a and a:GetLevel()<a:GetMaxLevel() and h:GetLevel()>=(k=="mana_void" and 6*(a:GetLevel()+1) or 2*a:GetLevel()+1) then h:UpgradeAbility(a) break end
  end
 end
 if z.eta and t>=z.eta then
  for _,item in ipairs(z.pack) do h:AddItem(item) end
  z.pack={} z.eta=nil z.verify=t+.35
  h:CalculateStatBonus(true)
 end
 if z.verify and t>=z.verify then
  z.verify=nil
  local bf,i=inv(h,"item_bfury")
  if z.sent>=2 and not z.bf then
   assert(bf and i<6,"bfury missing")
   z.bf=t z.pre={z.lh,z.miss,z.wild}
   z.bfGold=funds(z)-z.start
   note(string.format("BF %d t%.1f L%d dmg%.1f G%d lh%d miss%d N%d",z.pid,t,h:GetLevel(),h:GetAverageTrueAttackDamage(nil),z.bfGold,z.lh,z.miss,z.wild))
  end
  if z.sent>=6 then assert(inv(h,"item_yasha"),"yasha missing") end
 end
 local q=queue[z.index]
 if q and not z.eta and not z.verify and PlayerResource:GetGold(z.pid)>=q[1] then
  local item=assert(CreateItem(q[2],h,h),q[2])
  local cost=item:GetCost()
  assert(cost==q[1],q[2].." cost "..cost)
  local before=PlayerResource:GetGold(z.pid)
  h:SpendGold(cost,DOTA_ModifyGold_PurchaseItem or 4)
  assert(before-PlayerResource:GetGold(z.pid)==cost,"purchase")
  z.spent=z.spent+cost z.pack[#z.pack+1]=item
  if z.index~=1 then z.eta=t+21 z.sent=z.index end
  z.index=z.index+1
 end
end
local function finalGrowth(z)
 local u=z.h
 local b=inv(u,"item_bfury") and 1 or 0
 local y=inv(u,"item_yasha") and 1 or 0
 local wand=inv(u,"item_magic_wand") and 1 or 0
 local gold=PlayerResource:GetGold(z.pid)
 print(string.format("XP %d L%d X%d dmg%.1f BF%d W%d Y%d spent%d cash%d pass%d",z.pid,u:GetLevel(),u:GetCurrentXP(),u:GetAverageTrueAttackDamage(nil),b,wand,y,z.spent,gold,z.passive))
 print(string.format("CLEAVE %d picks%d dmg%d kills%d multi%d",z.pid,z.choices,z.splash,z.sidekills,z.multi))
end


