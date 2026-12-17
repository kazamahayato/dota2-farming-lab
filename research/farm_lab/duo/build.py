from pathlib import Path
import sys,json
root=Path(__file__).resolve().parent
p=root.parent/'micro_rl'/'build.py'
exec(p.read_text(encoding='utf-8-sig').split("src='-- Single-player")[0],d:={'__file__':str(p)})
shared=d['shared'].replace('local function loadHero()\n h=getH()', 'local function equip(h)').replace(' c=findC()','').replace(' h:SetGold(S.rg,true) h:SetGold(S.ug,false)','')
setup=d['setup'].replace('Players(2,0)','Players(2,1)').replace('SetPreGameTime(30)','SetPreGameTime(12)').replace('hook(gm)','hook(gm)')
act=(p.parent/'stage3b_candidate.lua').read_text().split('return act')[0].replace('u:GetTeamNumber()==3','u:GetTeamNumber()==h:GetTeamNumber()').replace('ExecuteOrderFromTable({','send(z,{')
src='-- Duo local\nlocal S='+d['lua'](d['data'])+'\n'+shared+(root/'common.lua').read_text(encoding='utf-8-sig')+'\n'+act+(root/'play.lua').read_text(encoding='utf-8-sig')+'\n'+setup
prior={int(k):v for k,v in json.loads((root/'prior.json').read_text()).items()} if (root/'prior.json').exists() else {}
src=src.replace('local round=0','local prior='+d['lua'](prior)+'\nlocal round=0')
d['LuaRuntime']().execute(src)
pack=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_duo')
dest=pack/'scripts/vscripts/addon_game_mode.lua'
if pack.exists():assert dest.read_bytes().startswith(b'-- Duo local')
dest.parent.mkdir(exist_ok=True,parents=True)
(pack/'addoninfo.txt').write_bytes((p.parent.parent/'live_probe/addoninfo.txt').read_bytes())
(dest.parent/'farm_partner.lua').write_text('function Spawn() end\n')
dest.write_bytes(src.encode('ascii'))
print(len(src))

