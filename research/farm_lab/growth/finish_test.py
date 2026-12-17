from focus_build import LuaRuntime,read
from finish_build import lab
s=lab.s
prefix=read("unstick_test.py").split('vm.execute("""')[1].split('"""+read')[0]
vm=LuaRuntime(unpack_returned_tuples=True)
vm.execute(prefix+s[s.index('local function lethal'):s.index('local prior=',s.index('local function act('))]+"""
local hp=150
local u={IsNull=function() return false end,IsAlive=function() return true end,
GetTeamNumber=function() return 2 end,entindex=function() return 10 end,
GetHealth=function() return hp end, GetMaxHealth=function() return 550 end,
GetPhysicalArmorValue=function() return 0 end,GetAbsOrigin=function() return Vector(110,0,0) end}
local h=z.h
h.GetAbsOrigin=function() return Vector(0,0,0) end
h.GetAverageTrueAttackDamage=function() return 100 end
h.GetTeamNumber=function() return 3 end
local ally={entindex=function() return 12 end,GetMaxHealth=u.GetMaxHealth,IsNull=u.IsNull,IsAlive=u.IsAlive,GetTeamNumber=h.GetTeamNumber,GetAttackTarget=function() return u end}
z.ids={[10]=true} z.goal=Vector(1000,0,0) z.dead=0 z.orders=0 z.hits=0
local function test(start,friend)
 for i=0,14 do act(z,start+i*.1,h,friend and {{u=u},{u=ally}} or {{u=u}}) end
end
test(601,true)
assert(z.orders==0)
z.dir=-1
test(603,false)
assert(z.orders==0)
z.dir=1
for i=0,16 do hp=150-i act(z,605+i*.1,h,{{u=u}}) end
assert(z.orders==0)
test(608,false)
assert(z.orders==1 and z.breaks==1 and order.OrderType==4)
z.id=nil hp=85
act(z,611,h,{{u=u}})
assert(z.orders==2 and z.breaks==1)
""")
print("PASS stable unfocused creep, allied attacks, decreasing HP, lethal hit and opponent")


