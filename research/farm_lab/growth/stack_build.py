from pathlib import Path
import json,sys
b=Path(__file__).resolve().parent
def read(f):return (b/f).read_text(encoding='utf-8-sig')
base=read('two_build.py')
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
s=read('horizon_game.lua')
m=json.loads(read('horizon01.json'))['approx_model_n_gold_seconds']
s=s[:s.index('R.model={')]+'R.model={'+','.join('%s={n=%s,g=%s,s=%s}'%(k,*v) for k,v in m.items())+'}\n'+s[s.index('local H={'):]
s=s.replace('  if t<a.due+.45 then','''  local closest=9999
  local new=0
  for _,u in ipairs(list) do
   if neutral(u) then
    local d=dist(u:GetAbsOrigin(),a.p)
    if a.ids[u:entindex()] then closest=math.min(closest,d)
    elseif d<490 and not a.seen[u:entindex()] then new=new+1 end
   end
  end
  if closest<9999 then a.peak=math.max(a.peak,closest) end
  if t<=a.due then a.edge=closest a.hero=dist(p,a.p) end
  if t>=a.due and t<a.due+.6 then a.early=math.max(a.early,new) end
  if t<a.due+1.55 then''')
s=s.replace('old%d new%d",a.t,a.p.x,a.p.y,old,new','old%d new%d peak%.0f at%.0f hero%.0f early%d",a.t,a.p.x,a.p.y,old,new,a.peak,a.edge,a.hero,a.early')
s=s.replace('H.pull={p=a.p','H.pull={peak=0,edge=0,hero=0,early=0,p=a.p').replace('t<1195','t<1140')
s=s.replace(' if a and a.kind=="N" and phase>=53 and phase<=56.6',' if a and a.kind=="N" and phase>=53.7 and phase<=55.7')
s=s.replace(' local z=heroes[a.entindex_attacker_const]',' if heroes[a.entindex_victim_const] and heroes[a.entindex_victim_const].dir==1 then return false end\n  local z=heroes[a.entindex_attacker_const]')
s=s.replace(' started=true\n return true',' team[3].h:RemoveModifierByName("modifier_invulnerable")\n started=true\n return true')
s=s.replace('started=false speed(speed0)','team[3].h:AddNewModifier(team[3].h,nil,"modifier_invulnerable",{}) started=false speed(speed0)')
s=s.replace(' local exit=p+(g-p):Normalized()*1430',''' local exit=p+(g-p):Normalized()*1430
   local topScore=-1e8
   for i=0,15 do
    local dir=Vector(math.cos(i*math.pi/8),math.sin(i*math.pi/8),0)
    local q=p+dir*1380
    if side(z,q)>170 then
     local score=-dist(q,g)*.15+dist(q,a.p)*.35
     for j=1,6 do
      local pt=GetGroundPosition(p+dir*(j*220),nil)
      if not GridNav:IsTraversable(pt) or GridNav:IsBlocked(pt) then score=score-600 end
     end
     if score>topScore then topScore=score exit=q end
    end
   end''')
s=s.replace('if AppendToLogFile then','if false then')
exec(base[base.index('LuaRuntime().execute(s)'):].replace('farm_two','farm_stack').replace('two_game.lua','stack_game.lua'))
