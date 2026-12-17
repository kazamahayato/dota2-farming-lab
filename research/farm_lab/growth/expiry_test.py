import expiry_live as e
from focus_build import LuaRuntime
s=e.lab.s
snippet=s[s.index('local survival='):s.index('local function calibrate(')]
vm=LuaRuntime(unpack_returned_tuples=True)
vm.execute('''local H={eta=0}
local team={[3]={t2={GetAbsOrigin=function() return 4000 end}}}
local function dist(x,y) return math.abs(x-y) end
'''+snippet+'''
function keep(h,d,t)
 local u={GetHealth=function() return h end,GetMaxHealth=function() return 600 end,
 entindex=function() return 1 end,GetAbsOrigin=function() return 0 end}
 X.life[1]={dps=d}
 X.allies={1,2,3,4}
 local a={group={u}}
 deadlines(a,0)
 return remaining(a,t)
end
''')
f=vm.globals().keep
for hp in [1,50,100,200,300,400,500,599,600,900]:
 for d in [0,5,18,37,63,90,200]:
  x=[f(hp,d,t/2) for t in range(121)]
  assert all(0<=v<=1 for v in x)
  assert all(a+1e-9>=b for a,b in zip(x,x[1:])),(hp,d,x)
assert f(220,70,5)<f(220,10,5)
print('70 health/damage profiles passed')
print('220 HP, arrival in 5 seconds, low/high DPS',f(220,10,5),f(220,70,5))
