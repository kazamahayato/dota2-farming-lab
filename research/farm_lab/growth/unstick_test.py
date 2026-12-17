from focus_build import LuaRuntime,read
vm=LuaRuntime(unpack_returned_tuples=True)
vm.execute("""
local V={}
local mt={__index=V}
function Vector(x,y,z) return setmetatable({x=x,y=y,z=z},mt) end
mt.__add=function(a,b) return Vector(a.x+b.x,a.y+b.y,0) end
mt.__sub=function(a,b) return Vector(a.x-b.x,a.y-b.y,0) end
mt.__mul=function(a,b) return Vector(a.x*b,a.y*b,0) end
function V:Length2D() return math.sqrt(self.x^2+self.y^2) end
function GetGroundPosition(p) return p end
local H={range=1100}
local R={active={id="L",useBlink=false}}
local order
local function send(z,o) order=o end
local function dist(a,b) return (a-b):Length2D() end
local function side(z,p) return z.dir*((p.x+5805)*.25385+p.y-3946) end
local GridNav={IsTraversable=function() return true end,IsBlocked=function() return false end}
local ready=false
local ab={IsFullyCastable=function() return ready end,entindex=function() return 9 end,GetCooldownTimeRemaining=function() return 0 end}
local z={dir=1,mode="go",h={Stop=function() end,entindex=function() return 1 end,FindAbilityByName=function() return ab end}}
"""+read('unstick.lua')+"""
local p=Vector(-4850,3900,0)
local q=Vector(-6290,4170,0)
assert(not jammed(z,600,p,1450))
assert(not jammed(z,602,p,1450))
assert(jammed(z,602.4,p,1450))
assert(escape(z,602.4,p,q) and order.OrderType==1 and side(z,order.Position)>185)
ready=true
assert(escape(z,606,p,q) and order.OrderType==5 and side(z,order.Position)>185)
assert(dist(p,order.Position)<=1100.01)
for t=607,623 do assert(not jammed(z,t,p,180)) end
for t=624,644 do z.lastDmg=t-.4 assert(not jammed(z,t,p,500)) end
H.pull=true
assert(not jammed(z,654,p,1000))
H.pull=false
for i=1,20 do assert(not jammed(z,654+i,p+Vector(i*220,0,0),1500)) end
local a={p=p,kind='N'}
failed(a,700)
assert(avoid(a,701))
assert(not avoid({p=q,kind='N'},701))
assert(not avoid({p=p,kind='L'},701))
assert(not avoid(a,707.1))
GridNav.IsBlocked=function() return true end
assert(not escape(z,710,p,q))
""")
print("PASS movement, blink, combat, pull, blocked landing, expiry and half-map")

