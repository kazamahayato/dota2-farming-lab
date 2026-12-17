"""Check the console transcript, the deployment and the frozen evaluation policy."""
import hashlib,sys,json,re,csv
from pathlib import Path
b=Path(__file__).resolve().parent
text=(b/sys.argv[1]).read_text(encoding='utf-8-sig')
src=(b/'train.lua').read_text(encoding='ascii')
mod=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_lh_rl/scripts/vscripts/addon_game_mode.lua').read_bytes()
assert src.encode() in mod
assert hashlib.sha256(mod).hexdigest() in text
arms=[tuple(map(int,x)) for x in re.findall(r'arm (\d+) waves (\d+) lh (\d+) gold (\d+)',text)]
assert len(arms)==4 and sum(x[1] for x in arms)==24
seed,win,total,hud=map(int,re.search(r'END (\d+) policy (\d+) total (\d+)/240 HUD (\d+) speed 1',text).groups())
assert seed==int(re.search('local initial=(\\d+)',src)[1])
assert total+sum(x[2] for x in arms)==hud
assert win==max(arms,key=lambda x:x[3]/x[1])[0]
groups=re.findall(r'TAIL (\d) ([01234]{20}) sum (\d+)/80 G (\d+) hits (\d+) aimed (\d+)',text)
assert len(groups)==3
hits=[];money=0
for i,(k,d,lh,g,n,a) in enumerate(groups):
 assert i+1==int(k) and sum(map(int,d))==int(lh)
 hits.append(int(lh)); money+=int(g)
 print(k,lh,int(lh)/80, 'damage events',n,'aimed',a)
assert sum(hits)==total
print('Test',total,'/240',total/240,'gold',money)
print('Passed all three',min(hits)>72)
if min(hits)>72:
 p=re.search('local arms=(.*)',src)[1][1:-1].split('},{')[win-1].strip('{}')
 print('Selected',p)
 with (b/'stage1_test.csv').open('w',newline='') as f:
  out=csv.writer(f)
  out.writerow(['scenario','block','lane_creeps','last_hits'])
  for i,(_,digits,*_) in enumerate(groups):
   for j,c in enumerate(digits):out.writerow([seed+i*20+j,i+1,4,c])
 policy='local arms={{'+p+'}}\nlocal function time() return GameRules:GetDOTATime(false,false) end\n'+src[src.index('local function act('):src.index('local function begin()')].replace('act(z,t)','act(z,t,h,units)').replace('arms[z.j]','arms[1]')+'\nreturn act\n'
 sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
 from lupa.lua51 import LuaRuntime
 assert LuaRuntime().execute(policy)
 (b/'stage1_selected.lua').write_bytes(policy.encode())

