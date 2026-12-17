"""Bundle just the local single player map. Does not modify other add-ons."""
from pathlib import Path
import json,sys,hashlib
b=Path(__file__).resolve().parent
fast='--speed' in sys.argv
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
old=b.parent/'reset600'
s=json.loads((b.parent/'starts_600/9143741984.json').read_text(encoding='utf8'))
def pos(o):return [round((o[n]-128)*128,3) for n in ('x','y')]
h=s['hero'];e=s['economy']
assert s['q']==600 and h['side']==3 and h['hp']>0
def lua(v):
    if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x) for k,x in v.items())+'}'
    if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
    return json.dumps(v)
ab=dict(ManaBreak='mana_break',Blink='blink',Counterspell='counterspell',ManaVoid='mana_void')
data={'hero':pos(h),'courier':pos(s['courier']),'courHP':s['courier']['hp'],'lvl':h['level'],'xp':h['xp'],'hp':h['hp'],'mp':h['mana'],'rg':e['reliable'],'ug':e['unreliable'],'nw':e['nw'],
 'skills':['antimage_'+ab[r['ability_class'].split('_')[-1]] for r in s['upgrade_orders']],
 'items':{o['slot']:o['item'] for o in s['inventory'] if o['container']=='H'}}
assert len(data['items'])==10
reset=(old/'reset.lua').read_text(encoding='utf-8-sig')
shared=reset[:reset.index('local function spawn()')]
setup=reset[reset.index('function Precache(ctx)'):].replace('SetPreGameTime(2)','SetPreGameTime(30)').replace('gm:SetContextThink("ResetProbe",tick,.25)','hook(gm)\n gm:SetContextThink("FarmEpisode",tick,.25)')
micro=(b.parent/'micro_bc/micro_controller.lua').read_text(encoding='ascii')
assert micro.rstrip().endswith('return micro_controller')
micro=micro.rsplit('return micro_controller',1)[0]
src='-- Single-player farm RL\nlocal S='+lua(data)+'\n'+shared+micro+'\n'+(b/('speed.lua' if fast else 'train.lua')).read_text(encoding='utf-8-sig')+'\n'+setup
LuaRuntime().execute(src)
pack=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons')/('farm_speed_rl' if fast else 'farm_lh_rl')
dest=pack/'scripts/vscripts/addon_game_mode.lua'
if pack.exists():assert dest.exists() and dest.read_bytes().startswith(b'-- Single-player farm RL')
if '--check' in sys.argv:
 assert dest.read_bytes()==src.encode('ascii')
 print('Exact match',hashlib.sha256(dest.read_bytes()).hexdigest())
 sys.exit(0)
dest.parent.mkdir(exist_ok=True,parents=True)
(pack/'addoninfo.txt').write_bytes((b.parent/'live_probe/addoninfo.txt').read_bytes())
dest.write_bytes(src.encode('ascii'))
print(len(src),hashlib.sha256(dest.read_bytes()).hexdigest())
print(data['hero'],data['lvl'],data['items'])

