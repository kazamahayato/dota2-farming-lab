from focus_build import LuaRuntime,read
from unstick_turn import lab
s=lab.s
prefix=read("unstick_test.py").split('vm.execute("""')[1].split('"""+read')[0]
vm=LuaRuntime(unpack_returned_tuples=True)
vm.execute(prefix+s[s.index('local rescue='):s.index('local function updateRescue')]+"""
local hit=Vector(-5580,3941,0)
local prior=Vector(-5466,3957,0)
local goal=Vector(-6220,4140,0)
assert(dist(hit,prior)>105)
assert(side(z,hit)>0 and side(z,hit)<55 and side(z,prior)>95)
contact(738.7,hit)
assert(not rebound(z,738.8,prior,800))
contact(739,hit)
assert(rebound(z,739.1,prior,800))
assert(not rebound(z,739.1,prior,200))
H.pull=true
assert(not rebound(z,739.1,prior,800))
H.pull=false
z.lastDmg=739
assert(not rebound(z,739.1,prior,800))
z.lastDmg=730
for _,cast in ipairs({false,true}) do
 ready=cast
 assert(escape(z,739.1,prior,goal))
 assert(order.OrderType==(cast and 5 or 1))
 assert(side(z,order.Position)>185)
 assert(not rebound(z,739.2,prior,800))
 rescue.last=nil
end
assert(not rebound(z,739.5,prior,800))
contact(741,hit)
contact(741.1,Vector(-6200,4110,0))
assert(not rebound(z,741.2,prior,800))
""")
print("PASS replayed edge coordinates, expiry, near, damage, pull, walk, blink, debounce")
