"""Check the transcribed in-game group totals, export the frozen policy and a comparison table."""
from pathlib import Path
import csv,sys,hashlib,re
b=Path(__file__).resolve().parent
s=(b/'speed.lua').read_text(encoding='ascii')
mod=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_speed_rl/scripts/vscripts/addon_game_mode.lua').read_bytes()
log=(b/'speed_console.txt').read_text(encoding='utf-8-sig')
assert s.encode() in mod and hashlib.sha256(mod).hexdigest() in log
arms=[tuple(map(int,x)) for x in re.findall(r'arm (\d+) lh (\d+) ms (\d+) G (\d+)',log)]
assert [x[0] for x in arms]==list(range(1,7))
seed,win,hud=map(int,re.search(r'END seed (\d+) policy (\d+) HUD (\d+) speed 1',log).groups())
assert int(re.search('local initial=(\\d+)',s)[1])==seed
assert max((a for a in arms if a[1]>=.9*32),key=lambda a:a[1]*12000-a[2])[0]==win
for j,n,t,g in arms:print('train',j,n,t/8000,(12*n-t/1000)/8)
rows=re.findall(r'block (\d) ([0-4]{10}) lh (\d+) ms (\d+) G (\d+) hits (\d+)',log)
assert len(rows)==6
totals=[[0]*4 for i in range(2)]
table=[]
for i,(k,d,n,t,g,hits) in enumerate(rows):
 assert int(k)==i+1 and sum(map(int,d))==int(n)
 v=list(map(int,[n,t,g,hits]))
 totals[i%2]=[x+y for x,y in zip(totals[i%2],v)]
 table.append([seed+i//2*10,['baseline','selected'][i%2],*v])
assert sum(a[1] for a in arms)+sum(t[0] for t in totals)==hud
for n,t,g,hits in totals:print('test',n,n/120,t/30000,g,hits,(n*12-t/1000)/30)
print('reduction',1-totals[1][1]/totals[0][1])
with (b/'speed_blocks.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['first_scenario','policy','last_hits_of_40','total_ms','gold','hits']);w.writerows(table)
p=re.search('local arms=(.*)',s)[1][1:-1].split('},{')[win-1].strip('{}')
print('selected',p)
policy='local arms={{'+p+'}}\n'+s[s.index('local function act('):s.index('local function begin()')].replace('act(z,t)','act(z,t,h,units)').replace('arms[z.j]','arms[1]')+'\nreturn act\n'
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
assert LuaRuntime().execute(policy)
(b/'stage2_selected.lua').write_bytes(policy.encode())

