"""Optional lane opportunity counters on top of the unchanged 960-range baseline."""
import legs_build as lab
lab.put('local function hook(gm)',r'''
local opp={}
local function opportunities(u,z,t)
 if t<840 or t>=1200 or u:GetTeamNumber()~=2 or not lane(u) then return end
 local p=u:GetAbsOrigin()
 if not top(p) then return end
 local f=team[3]
 local minute=math.floor(t/60)
 local r=opp[minute] or {0,0,0,0,0,0,0}
 opp[minute]=r
 local d=dist(f.h:GetAbsOrigin(),p)
 local k=side(f,p)<0 and 1 or z==f and 2 or d<=750 and 3 or d<=2000 and 4 or 5
 r[k]=r[k]+1
 if k>=3 and R.active and R.active.kind=="N" then r[6]=r[6]+1 end
 if k>=3 and H.pull then r[7]=r[7]+1 end
end
local function hook(gm)''')
lab.put('  track(z,u,true)','  opportunities(u,z,now())\n  track(z,u,true)')
lab.put('   showlegs()',r'''   print("MIN outside taken near mid far targetingN pulling")
   for j=14,19 do if opp[j] then print("MIN "..j.." "..table.concat(opp[j]," ")) end end
   showlegs()''')
lab.deploy('farm_lane_stats',lab.s)
