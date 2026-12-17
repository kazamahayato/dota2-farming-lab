from pathlib import Path
import sys,hashlib
b=Path(__file__).resolve().parent
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
dest=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_lab_probe/scripts/vscripts/addon_game_mode.lua')
code='\n'.join((b/n).read_text(encoding='utf-8-sig') for n in ['model.lua','actions.lua','suite.lua'])
LuaRuntime().execute(code)
old=dest.read_bytes()
assert old==(b.parent/'live_probe/deployed.lua').read_bytes() or (old.startswith(b'local modelID=') and b'-- Farm control local' in old)
dest.write_bytes(code.encode('ascii'))
assert dest.read_bytes()==code.encode('ascii')
print('deployed',len(code),hashlib.sha256(dest.read_bytes()).hexdigest())
