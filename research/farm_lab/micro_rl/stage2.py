"""Construct a separate time-pressure experiment from the verified first stage."""
from pathlib import Path
b=Path(__file__).resolve().parent
s=(b/'train.lua').read_text(encoding='ascii')
def cut(i,j,r):
 global s
 a=s.index(i);s=s[:a]+r+s[s.index(j,a):]
cut('-- One episode','local records=', '''-- Score in game seconds. One missed last hit costs 12 seconds.
local speed0,loaded,ep,stage,at,active,win=nil,false,0,"warm",0,nil,nil
-- melee cap, ranged cap, pressure, approach, buffer, reservation, ranged bonus
local arms={{84,99,3,140},{84,99,3,140,12,0,0},{84,99,3,140,28,12,0},{84,99,3,140,45,22,80},{84,99,3,140,55,25,-90},{84,99,3,140,70,35,0}}
local trainN,testN=48,60
local blocks={}
local initial=701
local A={}
''')
s=s.replace('{n=0,g=0,lh=0}','{n=0,g=0,lh=0,ms=0}')
s=s.replace('active.dead=active.dead+1','active.dead=active.dead+1 if active.dead==4 then active.ms=math.floor(1000*(time()-active.t)+.5) end')
cut('local function choose','local function lane','''local function choose()
 local best,top=1,-math.huge
 for i,a in ipairs(A) do
  local v=(12000*a.lh-a.ms)/a.n
  if v>top and a.lh>=.9*4*a.n then best,top=i,v end
 end
 return best
end
''')
s=s.replace('-- Position for incoming damage. Never issue an attack above the conservative last-hit cap.','-- Reserve the next swing for lethal targets, otherwise soften a healthy creep.')
s=s.replace(' local focus={}', ' local prep,benefit,urgent=nil,-math.huge,false\n local focus={}')
s=s.replace('   local r=(hp-cap)', '''   if a[5] then
    if f>0 and hp<=cap+a[6]*f then urgent=true end
    local utility=hp-.18*d-12*f+(ranged and a[7] or 0)
    if hp>cap+a[5]+12*f and utility>benefit then prep=u benefit=utility end
   end
   local r=(hp-cap)''')
s=s.replace(' if z.id then h:Stop()', ''' if not ready and prep and not urgent then target=prep ready=true end
 if z.id then h:Stop()''')
s=s.replace('  j=choose(true)\n  seed=A[j].n%8+1','  j=(ep-1)%#arms+1\n  seed=600+math.ceil(ep/#arms)')
s=s.replace('  seed=initial+n-1\n  tag="test"\n  j=win','''  seed=initial+math.floor((n-1)/2)
  local base=n%4==0 or n%4==1
  tag=base and "base" or "test"
  j=base and 1 or win''')
s=s.replace(' assert(h:GetLevel()==',''' for i=0,5 do assert(h:GetItemInSlot(i):GetAbilityName()==S.items[i],"inventory") end
 assert(math.abs(h:GetAgility()-52.8)<.2 and math.abs(h:GetAverageTrueAttackDamage(nil)-98)<=1,"stats")
 assert(h:GetLevel()==''')
s=s.replace('  a.n=a.n+1','  a.ms=a.ms+z.ms\n  a.n=a.n+1').replace('win=choose(false)','win=choose()')
cut(' if ep>trainN then',' clear()\n stage=', ''' if ep>trainN then
  local i=math.floor((z.seed-initial)/10)*2+(z.tag=="base" and 1 or 2)
  local r=blocks[i] or {lh=0,g=0,ms=0,hits=0,line=""}
  r.lh=r.lh+lh r.g=r.g+z.gold r.hits=r.hits+z.hits r.ms=r.ms+z.ms
  r.line=r.line..lh blocks[i]=r
 end
 print("SW "..ep.." "..z.tag.." "..z.j.." "..lh.." "..z.ms)
''')
cut('local function finish()', 'local function run()', '''local function finish()
 for j,a in ipairs(A) do print("S2 arm "..j.." lh "..a.lh.." ms "..a.ms.." G "..a.g) end
 for i,r in ipairs(blocks) do
  print("S2 block "..i.." "..r.line.." lh "..r.lh.." ms "..r.ms.." G "..r.g.." hits "..r.hits)
 end
 print("S2 END seed "..initial.." policy "..win.." HUD "..h:GetLastHits().." speed "..Convars:GetFloat("host_timescale"))
end
''')
(b/'speed.lua').write_text(s,encoding='ascii')

