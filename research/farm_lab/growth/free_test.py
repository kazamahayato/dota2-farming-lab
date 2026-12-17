from pathlib import Path
import sys
b=Path(__file__).resolve().parent
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
s=(b/'free.lua').read_text()
def part(a,c):
 i=s.index('local function '+a+'(')
 return s[i:s.index('local function '+c+'(',i)]
lua=LuaRuntime()
lua.execute('''
local mt={}
function Vector(x,y,z) return setmetatable({x=x,y=y,z=0,Length2D=function(p)return math.sqrt(p.x*p.x+p.y*p.y)end},mt) end
mt.__sub=function(a,b) return Vector(a.x-b.x,a.y-b.y) end
mt.__add=function(a,b) return Vector(a.x+b.x,a.y+b.y) end
mt.__mul=function(a,b) return Vector(a.x*b,a.y*b) end
function GetGroundPosition(p) return p end
function xy(p) return Vector(p[1],p[2]) end
local all={}
function FindUnitsInRadius(team,p,r,d) if d==1400 then return {} end return all end
function unit(x,y,team)
 return {GetAbsOrigin=function()return Vector(x,y)end, GetTeamNumber=function()return team end,
 GetUnitName=function()return team==4 and "npc_dota_neutral_test" or "npc_dota_creep_goodguys_melee" end,
 entindex=function()return 1 end, Stop=function()end,FindAbilityByName=function()return nil end}
end
local sent
function ExecuteOrderFromTable(a) sent=a.Position end
'''+part('lane','inv')+s[s.index('local function plan('):s.index('local edge=')]+'''
local count=0
local function check(x,y,...)
 local z={dir=1,h=unit(-6220,4560,3),arm=1,t2=unit(-6200,6200,3),seen={},entry=0,moves=0}
 all={...}
 sent=nil
 plan(z,740,{})
 assert(sent and math.abs(sent.x-x)<1 and math.abs(sent.y-y)<1)
 count=count+1
end
check(6700,5000,unit(6700,5000,4))
check(-2610,4000,unit(-2610,4000,4),unit(-6200,3800,4))
check(-4000,4870,unit(-4000,4870,4),unit(-6200,7500,2))
check(-6200,4700,unit(-4000,4870,4),unit(-6200,4700,2))
check(6000,5800,unit(6000,5800,2))
check(-6220,4560,unit(-6200,3900,2),unit(-6200,3900,4))
print("PASS",count)
''')
