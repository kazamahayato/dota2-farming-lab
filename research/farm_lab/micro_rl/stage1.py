from pathlib import Path
b=Path(__file__).resolve().parent
s=(b/'baseline_no_limit.lua').read_text(encoding='utf-8-sig')
def cut(start,end,r):
 global s
 i=s.index(start); j=s.index(end,i)
 s=s[:i]+r+s[j:]
cut('local arms=', 'local A=', '''local arms={{85,100,1,118},{86,103,0.5,145},{88,101,2,110},{84,99,3,140}}
local trainN,testN=24,60
local blocks={}
local initial=401
''')
cut('  seed=8+', ' h:Stop()', '''  seed=initial+n-1
  tag="test"
  j=win
 end
''')
s=s.replace('local function begin()', (b/'tail.lua').read_text(encoding='utf-8-sig')+'\nlocal function begin()').replace('moves=0}', 'moves=0,hits=0}')
s=s.replace(' gm:SetModifyGoldFilter',''' gm:SetDamageFilter(function(_,a)
  if active and a.entindex_attacker_const==h:entindex() and active.ids[a.entindex_victim_const] then
   local v=EntIndexToHScript(a.entindex_victim_const)
   if time()-(active.lastDmg or -1)>.10 then
    active.hits=active.hits+1
    if active.id~=a.entindex_victim_const then steps.auto=(steps.auto or 0)+1 end
    if v:GetHealth()>a.damage then
     steps.early=(steps.early or "")..v:GetHealth().."/"..math.floor(a.damage)..","
    end
   end
   active.lastDmg=time()
  end
  return true
 end,gm)
 gm:SetModifyGoldFilter''')
s=s.replace('  speed(6)','  speed(12)').replace('  loadHero()','''  loadHero()
  h:AddNewModifier(h,nil,"modifier_invulnerable",{})
''').replace('assert(h:IsAlive(),"hero lost")','assert(h:IsAlive() and h:IsInvulnerable() and not h:IsDisarmed(),"protection failed")')
cut('   local act,r=', '  end\n elseif stage=="settle"', '   act(z,t)\n')
cut('local function finish()', 'local function run()', '''local function finish()
 local total=0
 print("TAIL stray "..(steps.auto or 0).." early "..(steps.early or ""):sub(1,75))
 for j,a in ipairs(A) do print("TAIL arm "..j.." waves "..a.n.." lh "..a.lh.." gold "..a.g) end
 for i,z in ipairs(blocks) do
  print("TAIL "..i.." "..z.line.." sum "..z.lh.."/80 G "..z.g.." hits "..z.hits.." aimed "..z.aim)
  total=total+z.lh
 end
 print("TAIL END "..initial.." policy "..win.." total "..total.."/240 HUD "..h:GetLastHits().." speed "..Convars:GetFloat("host_timescale"))
end
''')
s=s.replace(' clear()\n stage=', ''' if ep>trainN then
  local i=math.ceil((ep-trainN)/20)
  local b=blocks[i] or {lh=0,g=0,hits=0,aim=0,line=""}
  b.lh=b.lh+lh b.g=b.g+z.gold b.hits=b.hits+z.hits b.aim=b.aim+z.aim
  b.line=b.line..lh blocks[i]=b
 end
 print("TAIL wave "..ep.." k "..lh.." hits "..z.hits.." orders "..z.orders)
 clear()
 stage=''')
(b/'train.lua').write_text(s,encoding='ascii')

