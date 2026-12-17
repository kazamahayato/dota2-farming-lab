from focus_build import *
s=read('focus_lab.lua').replace('--FOCUS',focus)
s=s.replace('local rad=', 'local rad=.48+').replace('u:SetAbsOrigin(p)','''u:SetAbsOrigin(p)
  local mx=u:GetMaxHealth()+60
  u:SetBaseMaxHealth(mx)
  u:SetMaxHealth(mx)
  u:SetHealth(mx)
  assert(u:GetHealth()==mx)''')
s=s.replace('waitUntil=t+2','''GameRules:GetGameModeEntity():SetContextThink("agiBoots",function()
   ExecuteOrderFromTable({UnitIndex=h:entindex(),OrderType=8,AbilityIndex=h:GetItemInSlot(2):entindex(),Queue=0})
  end,.6)
  waitUntil=t+2''')
s=s.replace('orig=1 Convars','orig=Convars:GetFloat("host_timescale") Convars')
deploy('farm_focus_mid',s)
