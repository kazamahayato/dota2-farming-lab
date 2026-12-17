from tempo_build import helper,s
from focus_build import read,LuaRuntime
prefix=read("unstick_test.py").split('vm.execute("""')[1].split('"""+read')[0]
LuaRuntime().execute(prefix+helper+"""
local function creep(hp,x)
 return {GetAbsOrigin=function()return Vector(x,4500,0)end,GetHealth=function()return hp end,
 GetMana=function()return 0 end,GetPhysicalArmorValue=function()return 0 end}
end
local a={group={creep(520,-100),creep(520,0),creep(520,100)},center=Vector(0,4500,0),size=3,sec=6}
predictCamp(z,a,.8,130)
local normal=a.work
z.bf=780
predictCamp(z,a,.8,130)
assert(a.work<normal and a.work>=0)
local tight=a.work
a.group[1]=creep(520,-520)
predictCamp(z,a,.8,130)
assert(a.work>tight)
a.group[1]=creep(1300,-520)
local prior=a.work
predictCamp(z,a,.8,130)
assert(a.work>prior)
a.t=800 a.travel=4 a.hitAt=805 a.killTime=812 a.lastKill=a.center a.key="BN" a.matched=3
scoreTempo(a,z)
assert(T.full.n==1 and T.post.n==1 and T.all.old==2 and T.all.clear==7 and T.all.move==5)
a.lastKill=nil scoreTempo(a,z)
assert(T.miss==1 and T.all.n==1)
""")
print("PASS health, grouping, cleave, timing, exclusions")
