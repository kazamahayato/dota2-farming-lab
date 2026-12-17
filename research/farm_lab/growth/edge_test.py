from focus_build import LuaRuntime,read
from unstick_edge import lab
s=lab.s
vm=LuaRuntime(unpack_returned_tuples=True)
prefix=read('unstick_test.py').split('vm.execute("""')[1].split("local function send")[0]
vm.execute(prefix+"""
local GridNav={IsTraversable=function(_,q) return q.y>=4020 end,IsBlocked=function() return false end}
local function now() return 704 end
"""+s[s.index('local function dist(a,b)'):s.index('local function send(z,a)')]+s[s.index('local edge=1e6'):s.index('local function reportEdge()')]+"""
local z={dir=1}
local p=Vector(-5571,3938,0)
local old=Vector(-5571,4030,0)
assert(side(z,p)<55 and not openPoint(safe(z,p)))
rim.prior=old
assert(protect(z,p)==old)
rim.prior=Vector(-5571,5060,0)
local to=protect(z,p)
assert(side(z,to)>=95 and openPoint(to) and dist(p,to)<=192)
assert(rim.bad==2 and rim.back==1)
""")
print("PASS boundary fallback")


