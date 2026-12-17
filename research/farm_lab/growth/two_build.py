from pathlib import Path
import sys
b=Path(__file__).resolve().parent
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
s=(b/'free.lua').read_text().replace('local function hook(gm)',(b/'two.lua').read_text(encoding='utf-8-sig')+'\nlocal function hook(gm)\n gm:SetModifyGoldFilter(pay,gm)')
s=s.replace(' local visible={}', ' local selected=z.dir==1 and choose(z,t,list,p) or nil\n local visible={}')
s=s.replace('if side(z,q)>=0 then','if side(z,q)>=0 and (z.dir<0 or (selected and selected.units[u:entindex()])) then')
s=s.replace('((z.dir==1 and side(z,q)>=0)', '((z.dir==1 and selected and selected.units[u:entindex()] and side(z,q)>=0)')
s=s.replace('details(team[3])','result(team[3],t,edge)')
s=s.replace('z.goal=wild and wild:GetAbsOrigin() or (z.dir==1 and p or xy(z.camp))','z.goal=wild and wild:GetAbsOrigin() or (z.dir==1 and R.active and living(R.active.nextunit) and R.active.nextunit:GetAbsOrigin() or xy(z.camp))')
LuaRuntime().execute(s)
p=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_two')
v=p/'scripts/vscripts'
v.mkdir(exist_ok=True,parents=True)
(p/'addoninfo.txt').write_bytes((p.parent/'farm_growth/addoninfo.txt').read_bytes())
(v/'farm_partner.lua').write_text('function Spawn() end\n')
(v/'addon_game_mode.lua').write_text(s,encoding='ascii')
(b/'two_game.lua').write_text(s,encoding='ascii')
