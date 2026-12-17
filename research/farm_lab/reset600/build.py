"""Build a separate single-player scene from the chosen 600s snapshot."""
from pathlib import Path
import sys, json, hashlib, re
b=Path(__file__).resolve().parent
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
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
 'items':{o['slot']:o['item'] for o in s['inventory'] if o['container']=='H'},
 'tower':{o['name']:o['hp'] for o in s['units'] if o['kind']=='T'},
 'units':[[o['name'],o['team'],*pos(o),o['hp'],o['maxhp'],o['dmg_min'],o['dmg_max'],o['gold_min'],o['gold_max']] for o in s['units'] if o['kind'] in ('N','L','S')]}
assert len(data['units'])==106 and len(data['items'])==10
mode=(b/'reset.lua').read_text(encoding='utf-8-sig')
addon='farm_reset_600'
if '--native' in sys.argv:
    addon='farm_native_600'
    setup=mode[mode.index('function Precache(ctx)'):]
    setup=setup.replace('SetPreGameTime(2)', 'SetPreGameTime(30)')
    setup=setup.replace(' GameRules:SetCreepSpawningEnabled(false)\n','').replace(' GameRules:SetGoldPerTick(0)\n','')
    shared=mode[:mode.index('local function round(tag)')]
    shared=shared[:shared.index('local start,done')] + shared[shared.index('local function say'):]
    mode=shared.replace('[R600]', '[N600]')+(b/'native.lua').read_text(encoding='utf-8-sig')+'\n'+setup
src='-- Farm reset local 600\nlocal S='+lua(data)+'\n'+mode
LuaRuntime().execute(src)
pack=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons')/addon
dest=pack/'scripts/vscripts/addon_game_mode.lua'
if pack.exists():assert dest.exists() and dest.read_bytes().startswith(b'-- Farm reset local 600')
dest.parent.mkdir(exist_ok=True,parents=True)
(pack/'addoninfo.txt').write_bytes((b.parent/'live_probe/addoninfo.txt').read_bytes())
dest.write_bytes(src.encode('ascii'))
print('deployed',len(src),hashlib.sha256(dest.read_bytes()).hexdigest())
print(data['units'][0],data['units'][7])
