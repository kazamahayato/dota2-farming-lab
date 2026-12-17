from long_state import *
from focus_build import deploy
import re
template=Path('replay17.py').read_text(encoding='utf-8-sig').split('new=st(m)')[0]
template=template.replace('9143647651','9149658284').replace(';t=1060',';t=1738.7').replace('Slot(2)','Slot(4)').replace('11798','27128').replace('-5236.3,4008.3','1888,2592').replace('-5236,4008','6362,5944').replace('SetHealth(1093) h:SetMana(484.63)','SetHealth(2380) h:SetMana(1323)').replace('164,true','489,true').replace('450,false','299,false')
exec(template)
s=s.replace('if r then\n    if z==r then','if r and r.h then\n    if z==r then')
s=s.replace('t<1045','t<1721').replace('t>=1047','t>=1723').replace('t<1044','t<1720').replace('t<1060','t<1738.7').replace('math.min(40,1100-t)','math.min(60,1858-t)').replace('t>=1200','t>=1858').replace('t<1200','t<1858')
s=s.replace('if t<1738.7 then','''if t>=1725 and not steps.attrs then
  steps.attrs=true
  h:SetBaseAgility(h:GetBaseAgility()+166-h:GetAgility())
  h:SetBaseStrength(h:GetBaseStrength()+109-h:GetStrength())

  h:CalculateStatBonus(true)
 end
 if t<1738.7 then''')
s=s.replace('h:SetHealth(2380)','if h:GetItemInSlot(15) then h:RemoveItem(h:GetItemInSlot(15)) end h:SetHealth(math.min(2380,h:GetMaxHealth()))')
s=s.replace('local function prep(t)','local function prep(t)').replace('  u:SetAbsOrigin(p)\n  if u:GetMaxHealth()', '  u:SetAbsOrigin(p)\n  if u:GetMaxHealth()')
# Sample both sides every half second, hand off nearby waves permanently.
m='9149658284';frame=st(m)
states={};names=set()
for ix in range(240):
 tm=1738.7+.5*ix;g=frame(tm)
 g=g[g.kind.isin(['L','S'])&(g.y+.25385*(g.x+5805)>=3946)&(g.x<4600)]
 for r in g.itertuples():
  if r.handle not in states:states[r.handle]=[r,[]]
  states[r.handle][1].append('[%d]={%d,%d,%d}'%(ix,r.x,r.y,r.hp))
  names.add(r.name)
lanes=','.join('{"%s",%d,%d,%d,%d,{%s}}'%(r.name,r.team,r.maxhp,r.gold_min,r.gold_max,','.join(v)) for r,v in states.values())
resp=[]
for tm in [1740,1800]:
 g=frame(tm+.6);prev=frame(tm-.2)
 g=g[(g.kind=='N')&(g.camp!='?')&~g.handle.isin(prev.handle)]
 for r in g.itertuples():
  names.add(r.name)
  resp.append('{%d,"%s",%.1f,%.1f,%d,%d,%d,%d}'%(tm,r.name,r.x,r.y,r.hp,r.maxhp,r.gold_min,r.gold_max))
print(len(states),len(resp),n.hp.sum(),items)
s=s.replace('local function prep(t)','local waves={'+lanes+'}\nlocal renew={'+','.join(resp)+'}\n'+Path('mirror122.lua').read_text()+'\nlocal function prep(t)')
s=s[:s.index(' if t>=1061.9')]+'''
 mirror(z,t)
 if t>=1858 then
  z.h:Stop() speed(speed0) started=false
  print(steps.report) print(steps.stats) print(steps.check)
  for _,v in ipairs(steps.rows or {}) do print(v) end
  print("SPAWN "..(steps.spawn or 0).." lanes "..(steps.lanes or 0).." released "..(steps.released or 0))
  print("SPLIT "..table.concat(steps.split or {}," "))
  print(string.format("END122 %.2f G%d L%d N%d LH%d W%d blink%d clip%d speed%.1f",t,R.gold,R.why[13] or 0,R.why[14] or 0,z.lh,z.wild,H.actual,z.clip,Convars:GetFloat("host_timescale")))
  return nil
 end
''' +s[s.index(' local list\n if not steps.scan'):]
s=s.replace(' PrecacheUnitByNameSync(heroName,ctx)',' PrecacheUnitByNameSync(heroName,ctx)\n'+'\n'.join(' PrecacheUnitByNameSync("'+k+'",ctx)' for k in sorted(names)))
deploy('farm_mirror122',s)
