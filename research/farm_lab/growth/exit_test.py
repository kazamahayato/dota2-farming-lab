from exit_build import s,helper,LuaRuntime
from focus_build import read
prefix=read("unstick_test.py").split('vm.execute("""')[1].split('"""+read')[0]
vm=LuaRuntime(unpack_returned_tuples=True)
vm.execute(prefix+helper+"""
local o=Vector(-4000,4500,0)
local c=Vector(-2900,4500,0)
local a={p=c,center=c}
assert(math.abs(landing(z,a,o).x+3010)<.01)
assert(dist(landing(z,a,c),c)==0)
assert(landing(z,{p=o},c)==o)
assert(landing(z,{p=o,center=Vector(-6000,2800,0)},o)==o)
local function stateKey() return 'a' end
R.V={}
R.model={PL={s=2,g=40}}
H.eta=90 H.camps={} H.plans=0 H.legs=0 H.max=0 H.routes={} H.save=0 H.casts=0 H.actual=0
local u={GetAbsOrigin=function() return c end}
ab.GetLevel=function() return 4 end
ab.GetCooldown=function() return 6 end
"""+s[s.index('local function route('):s.index('local function reportH')]+"""
local q={kind='N',group={u},p=c,key='PN',id='N1',sec=2,gain=120,size=1,d=1100}
local first=route(z,1196,o,{q},ab)
assert(first==q and first.useBlink)
assert(math.abs(first.estTime-2.35)<.001 and math.abs(first.estCD-3.65)<.001)
assert(E.tries==1 and E.diff==0)
ab.GetCooldownTimeRemaining=function() return 5 end
first=route(z,1196,o,{q},ab)
assert(not first.useBlink and first.estTime>4.8)
assert(first.estCD<.2)
""")
print('PASS exit projection, half, fallback, ready and cooling blink')
