from pathlib import Path
import sys
b=Path(__file__).resolve().parent
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
def read(n):return (b/n).read_text(encoding='utf-8-sig')
focus=read('camp_focus.lua')
def deploy(name,s):
 LuaRuntime().execute(s)
 v=b.parents[2]/'build'/name/'scripts/vscripts'
 v.mkdir(exist_ok=True,parents=True)
 (v.parent.parent/'addoninfo.txt').write_bytes((b.parents[2]/'addons/farm_free/addoninfo.txt').read_bytes())
 (v/'farm_partner.lua').write_text('function Spawn() end')
 (v/'addon_game_mode.lua').write_text(s,encoding='ascii')
