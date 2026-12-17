from pathlib import Path
import sys
b=Path(__file__).resolve().parent
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
s=(b/'generated.lua').read_text()
s=s.replace('local function hook(gm)',r'''
local runs,tot,available={},{},{}
local function audit(z,u,kill)
 if not z or z.dir~=1 or not z.bf or not u or u:IsNull() or u:GetTeamNumber()~=4 then return end
 local t,p=now(),z.h:GetAbsOrigin()
 local r=runs[#runs]
 if not r or t-r.last>3 or dist(p,r.p)>850 then
  r={t=t,last=t,p=p,n=0,a=0,h=0,name=u:GetUnitName():sub(18)}
  runs[#runs+1]=r
 end
 r.last=t
 if kill then r.n=r.n+1 else
 r.h=r.h+1
 if not r.hit or t-r.hit>.15 then r.a=r.a+1 r.hit=t end
 end
end
local function details(z)
 local d,k,a,h=0,0,0,0
 for j,r in ipairs(runs) do
 print(string.format("JR %d %.1f %.0f %.0f %.2f %d %d %d %s",j,r.t,r.p.x,r.p.y,r.last-r.t,r.n,r.a,r.h,r.name))
 d=d+r.last-r.t k=k+r.n a=a+r.a h=h+r.h
 end
 print(string.format("JA bf%.1f n%d sec%.2f swings%d hits%d line%d",z.bf,k,d,a,h,z.lh-z.pre[1]))
 for m,v in pairs(tot) do print(string.format("JM %s %.1f",m,v)) end
end
local function hook(gm)''').replace('if heroes[a.entindex_victim_const]', 'audit(z,EntIndexToHScript(a.entindex_victim_const),false)\n   if heroes[a.entindex_victim_const]').replace('then z.wild=z.wild+1','then audit(z,u,true) z.wild=z.wild+1')
s=s.replace(' if mode=="go" and dist(p,dest)', ''' if z.dir==1 and z.bf then
 local m=mode
 if mode=="go" then m=not dest and "unknown" or (dist(dest,xy(z.home))<1 and "home" or (wild and dist(dest,wild:GetAbsOrigin())<1 and "towild" or "toline")) end
 if mode=="line" and wild then m="line_wild" end
 tot[m]=(tot[m] or 0)+t-(z.at or t) z.at=t
 end
 if mode=="go" and dist(p,dest)''').replace('print("DUO DONE','details(team[3])\n   print("DUO DONE')
LuaRuntime().execute(s)
p=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_audit')
v=p/'scripts/vscripts'
v.mkdir(exist_ok=True,parents=True)
(p/'addoninfo.txt').write_bytes((p.parent/'farm_growth/addoninfo.txt').read_bytes())
(v/'farm_partner.lua').write_text('function Spawn() end\n')
(v/'addon_game_mode.lua').write_text(s,encoding='ascii')

