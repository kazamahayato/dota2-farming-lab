from pathlib import Path
import sys,json
b=Path(__file__).resolve().parent
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x) for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 return json.dumps(v,allow_nan=False)
a=json.loads((b/'all.json').read_text(encoding='utf8'))
reset=(b.parent/'reset600/reset.lua').read_text(encoding='utf-8-sig')
shared=reset[:reset.index('local function loadHero()')]
speed=(b.parent/'micro_rl/speed.lua').read_text(encoding='utf-8-sig')
hook=speed[speed.index('local function time()'):speed.index('local function choose()')]
act=(b.parent/'micro_rl/stage2_selected.lua').read_text(encoding='utf-8-sig').split('return act')[0].replace('GetTeamNumber()==3','GetTeamNumber()==h:GetTeamNumber()')
for team in (2,3):
 cases=[]
 if team==3:
  r=json.loads((b/'pro.json').read_text(encoding='utf8'))
  g=r['hero']
  pro=dict(m=r['match'],t=r['t'],x=g['x'],y=g['y'],yaw=g['yaw'],hp=g['hp'],xp=5684,lvl=8,agi=57.6,dmg=138,items={int(k):v for k,v in r['items'].items()},units=r['units'])
 for r in sorted(a,key=lambda r:r['t']):
  if r['near']<1500 or r['tower']<850 or r['jump']>=100 or r['side']!=team-2 or r['match']=='9147167777':continue
  g=r['hero'];v=r['attr']
  cases.append(dict(m=r['match'],t=r['t'],x=g['x'],y=g['y'],yaw=g['yaw'],hp=g['hp'],xp=v['xp'],lvl=v['level'],agi=g['agi'],dmg=g['bonus']+(g['lo']+g['hi'])/2,items={int(k):n for k,n in r['items'].items()},units=r['units']))
 if team==3:cases.append(pro)
 print(team,[(s['m'],s['t']) for s in cases])
 setup=reset[reset.index('function Precache(ctx)'):].replace('SetPreGameTime(2)','SetPreGameTime(30)').replace('gm:SetContextThink("ResetProbe",tick,.25)','hook(gm)\n gm:SetContextThink("FarmEpisode",tick,.25)')
 if team==2:setup=setup.replace('Players(2,0)','Players(2,1)').replace('Players(3,1)','Players(3,0)').replace('Assignment(0,3)','Assignment(0,2)')
 if team==3:hook=hook.replace('active.hits=active.hits+1','active.hits=active.hits+1 active.first=active.first or time()-active.t')
 src='-- Farm wave check\nlocal cases='+lua(cases)+'\nlocal active,speed0,A,records=nil,nil,{},{}\n'+shared+hook+act+(b/'run.lua').read_text(encoding='utf-8-sig')+'\n'+setup
 if team==3:src=src.replace('  print(line)','  line=line..string.format(" hits%d first%.2f",z.hits,z.first or -1)\n  print(line)')
 LuaRuntime().execute(src)
 pack=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons')/('farm_wave_check'+str(team))
 dest=pack/'scripts/vscripts/addon_game_mode.lua'
 if pack.exists():assert dest.read_bytes().startswith(b'-- Farm wave check')
 dest.parent.mkdir(exist_ok=True,parents=True)
 (pack/'addoninfo.txt').write_bytes((b.parent/'live_probe/addoninfo.txt').read_bytes())
 dest.write_bytes(src.encode('ascii'))


