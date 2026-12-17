from long_state import *
from free_build import s
from focus_build import deploy
m='9143647651';t=1060
a=data(m,True);i=a['I'];f=st(m)(t)
n=f.query('kind=="N" and camp!="?"')
assert len(n)==32
items=','.join('[%d]="%s"'%(r.slot,r.item) for r in i[(i.t<=t)&(i.container=='H')].drop_duplicates('slot',keep='last').itertuples() if r.item!='-')
rows=',\n'.join('{"%s",%.2f,%.2f,%d,%d,%d,%d}'%(r.name,r.x,r.y,r.hp,r.maxhp,r.gold_min,r.gold_max) for r in n.itertuples())
s=s[:s.index('local heroName')]+'''S.xp=11798 S.items={'''+items+'''}
S.skills={"antimage_mana_break","antimage_blink","antimage_mana_break","antimage_counterspell","antimage_blink","antimage_mana_void","antimage_blink","antimage_blink","antimage_mana_break","antimage_mana_break","antimage_counterspell","antimage_mana_void","antimage_counterspell"}
local snapshot={'''+rows+'''}
'''+s[s.index('local heroName'):]
s=s.replace('h:GetItemInSlot(1):SetCurrentCharges(5)','').replace('h:GetItemInSlot(3):entindex()','h:GetItemInSlot(2):entindex()')
s=s.replace('Vector(-5100,3600,0),nil,7800','Vector(0,0,0),nil,20000')
s=s[:s.index('local function prep(')]+'''
local function prep(t)
 if t<1045 then return false end
 if not team[3] then
  local z={h=getH(),dir=1,home={-5236,4008},camp={-4032,4672}}
  team[3]=z
  for _,u in ipairs(Entities:FindAllByClassname("npc_dota_tower")) do
   if u:GetUnitName():find("tower1_top") then u:ForceKill(false) end
   if u:GetUnitName():find("tower2_top") then team[u:GetTeamNumber()]={t2=u} end
  end
  z.t2=team[3].t2 team[3]=z
  for _,u in ipairs(world()) do if u:GetTeamNumber()==4 then UTIL_Remove(u) end end
  init(z)
 end
 local z=team[3] local h=z.h
 if t>=1047 and not steps.boot then
  ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(2):entindex(),Queue=0})
  steps.boot=true
 end
 if t<1060 then return false end
 local count,hp,wrong,shift=0,0,0,0
 for _,r in ipairs(snapshot) do
  local p=GetGroundPosition(Vector(r[2],r[3],0),nil)
  local u=assert(CreateUnitByName(r[1],p,false,nil,nil,4),r[1])
  u:SetAbsOrigin(p)
  if u:GetMaxHealth()~=r[5] then u:SetBaseMaxHealth(r[5]) u:SetMaxHealth(r[5]) end
  u:SetHealth(r[4])
  u:SetMinimumGoldBounty(r[6]) u:SetMaximumGoldBounty(r[7])
  hp=hp+u:GetHealth() count=count+1
  if u:GetTeamNumber()~=4 or u:GetHealth()~=r[4] or u:GetMinimumGoldBounty()~=r[6] or u:GetMaximumGoldBounty()~=r[7] then wrong=wrong+1 end
  shift=math.max(shift,dist(p,u:GetAbsOrigin()))
 end
 beginGrowth(z) z.bf=t z.arm=1
 h:SetGold(164,true) h:SetGold(450,false)
 h:SetAbsOrigin(GetGroundPosition(Vector(-5236.3,4008.3,0),nil))
 h:RemoveModifierByName("modifier_invulnerable")
 h:SetHealth(1093) h:SetMana(484.63)
 local b=h:FindAbilityByName("antimage_blink")
 b:EndCooldown()
 steps.at=t
 steps.report=string.format("SNAP %.2f count%d hp%d bad%d shift%.1f",t,count,hp,wrong,shift)
 steps.stats=string.format("HERO %d xp%d hp%d/%d mp%.0f/%d agi%.1f dmg%.1f atk%.3f blink%d",h:GetLevel(),h:GetCurrentXP(),h:GetHealth(),h:GetMaxHealth(),h:GetMana(),h:GetMaxMana(),h:GetAgility(),h:GetAverageTrueAttackDamage(nil),h:GetSecondsPerAttack(false),b:GetLevel())
 print(steps.report) print(steps.stats)
 started=true return true
end
''' +s[s.index('local function lethal('):]
s=s.replace('math.min(60,1200-t)','math.min(40,1100-t)').replace('t<580 and .15','t<1044 and .15')
i=s.index(' if t>=840 and not base');j=s.index('  local z=team[i] local p=z.h:GetAbsOrigin()',i)
s=s[:i]+'''
 local z=team[3]
 if t>=1061.9 and not steps.delivery then
  z.h:AddItem(CreateItem("item_diadem",z.h,z.h))
  z.h:CalculateStatBonus(true) steps.delivery=true
 end
 if t>=1062.3 and not steps.gear then
  steps.gear=string.format("EQUIP %.2f agi%.1f hp%d dmg%.1f atk%.3f",t,z.h:GetAgility(),z.h:GetMaxHealth(),z.h:GetAverageTrueAttackDamage(nil),z.h:GetSecondsPerAttack(false))
 end
 if t>=1080.4 and not steps.fresh then
  local counts={}
  for _,v in ipairs(world()) do
   if v:GetTeamNumber()==4 then
    for j,r in ipairs(snapshot) do
     if dist(v:GetAbsOrigin(),Vector(r[2],r[3],0))<750 then counts[j]=(counts[j] or 0)+1 break end
    end
   end
  end
  local list={}
  for j,c in pairs(counts) do list[#list+1]=j.."="..c end
  steps.fresh="FRESH "..table.concat(list," ")
 end
 if t>=1080 and not steps.mid then steps.mid=R.gold end
 if t>=1100 then
  z.h:Stop() speed(speed0) started=false
  print(steps.report) print(steps.stats) print(steps.gear)
  for _,l in ipairs(steps.rows or {}) do print(l) end
  print(string.format("REPLAY %.2f mid %d gold %d kills %d blink %d clip %d speed %.1f",t,steps.mid,R.gold,z.wild,H.actual,z.clip,Convars:GetFloat("host_timescale")))
  return nil
 end
 local list
 if not steps.scan or t>=steps.scan then list=world() steps.scan=t+.13 end
 for i=3,3 do
''' +s[j:]
s=s.replace(' first.t=t first.g=R.gold',''' steps.rows=steps.rows or {}
 steps.rows[#steps.rows+1]=string.format("GO %.2f %s gold %d kills %d",t,first.id,R.gold,z.wild)
 first.t=t first.g=R.gold''')
s=s.replace(' PrecacheUnitByNameSync(heroName,ctx)',' PrecacheUnitByNameSync(heroName,ctx)\n for _,r in ipairs(snapshot) do PrecacheUnitByNameSync(r[1],ctx) end')
s=s.replace('if heroes[a.entindex_victim_const] and heroes[a.entindex_victim_const].dir==1 then return false end','')
s=s.replace('steps.at=t','''steps.at=t
 local seen=0
 for _,unit in ipairs(world()) do if unit:GetTeamNumber()==4 then seen=seen+1 end end
 steps.check=string.format("CHECK visible%d origin %.1f %.1f speed %.1f",seen,h:GetAbsOrigin().x,h:GetAbsOrigin().y,h:GetMoveSpeedModifier(h:GetBaseMoveSpeed(),false))''').replace('print(steps.gear)','print(steps.gear) print(steps.check) print(steps.fresh)')
new=st(m)(1080.4).query('camp in ["B","D","E"]')
fresh=','.join('{"%s",%.2f,%.2f,%d,%d,%d,%d,%d}'%(r.name,r.x,r.y,r.hp,r.maxhp,r.gold_min,r.gold_max,dict(B=4,D=2,E=14)[r.camp]) for r in new.itertuples())
s=s.replace('local function prep(t)','local renewed={'+fresh+'}\nlocal function prep(t)').replace('  u:SetAbsOrigin(p)','  steps.original=steps.original or {} steps.original[u:entindex()]=u u:SetAbsOrigin(p)')
s=s.replace(' if t>=1080.4 and not steps.fresh then',"""
 if t>=1079 and t<1079.9 then
  for _,v in ipairs(world()) do if v:GetTeamNumber()==4 then steps.original[v:entindex()]=v end end
 end
 if t>=1079.95 and t<1082 then
  steps.replaced=steps.replaced or {}
  for _,j in ipairs({4,2,14}) do
   if not steps.replaced[j] then
    local center=Vector(snapshot[j][2],snapshot[j][3],0)
    local found=false
    for _,v in ipairs(world()) do
     if v:GetTeamNumber()==4 and dist(v:GetAbsOrigin(),center)<620 and steps.original[v:entindex()]~=v and v:GetUnitName():find("^npc_dota_neutral_") and not v:GetUnitName():find("split") then
      UTIL_Remove(v) found=true
     end
    end
    if found then
     steps.replaced[j]=true
     print("RESTORE "..j.." at "..t)
     for _,r in ipairs(renewed) do
      if r[8]==j then
       local p=GetGroundPosition(Vector(r[2],r[3],0),nil)
       local v=CreateUnitByName(r[1],p,false,nil,nil,4)
       v:SetAbsOrigin(p) v:SetBaseMaxHealth(r[5]) v:SetMaxHealth(r[5]) v:SetHealth(r[4])
       v:SetMinimumGoldBounty(r[6]) v:SetMaximumGoldBounty(r[7])
      end
     end
    end
   end
  end
 end
 if t>=1081.1 and not steps.fresh then""")
s=s.replace(' for _,r in ipairs(snapshot) do PrecacheUnitByNameSync',' for _,r in ipairs(renewed) do PrecacheUnitByNameSync(r[1],ctx) end\n for _,r in ipairs(snapshot) do PrecacheUnitByNameSync')
deploy('farm_replay17',s)
print(n.hp.sum())
e=a['E']
for end in [1080,1100]:
 print(e[e.t<=end].iloc[-1][['neutral','lh']]-e[e.t<=1060].iloc[-1][['neutral','lh']])
