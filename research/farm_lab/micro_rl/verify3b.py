from pathlib import Path
import json,sys,re,math
from statistics import mean
b=Path(__file__).resolve().parent
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
s=(b/'stage3b.lua').read_text()
arms=json.loads(s.split('local arms=')[1].splitlines()[0].replace('{','[').replace('}',']'))
waves=json.loads((b/'stage3b_waves.json').read_text())
assert len(set(map(str,waves)))==54 and len(arms)==6
def score(lh,ms,d,g):return (12000*lh-ms-1000*d/385)
def export(j):
 code='local arms={'+str(arms[j-1]).replace('[','{').replace(']','}')+'}\n'+s[s.index('local function act'):s.index('local function begin')].replace('act(z,t)','act(z,t,h,units)').replace('arms[z.j]','arms[1]').replace('z.j==3 or z.j==6',str(j in (3,6)).lower())+'\nreturn act\n'
 LuaRuntime().execute(code)
 return code
for j in range(1,7):export(j)
print('All controllers compiled')
if '--check' in sys.argv:sys.exit()
data=(b/'stage3b_console.txt').read_text(encoding='utf-8-sig').strip().splitlines()
assert len(data)==19
winner,hud=map(int,data[-1].split())
train=[tuple(map(int,line.split())) for line in data[:6]]
assert winner==max(range(2,7),key=lambda j:score(*train[j-1])/18-(1e6 if train[j-1][0]<.95*72 else 0))
pairs=[(sum(map(int,line.split()[0])),*map(int,line.split()[1:])) for line in data[6:-1]]
assert all(len(line.split()[0])==6 for line in data[6:-1])
assert sum(r[0] for r in train+pairs)==hud
for l,ms,d,g in pairs:
 assert 0<=l<=24 and 35*l<=g<=40*l+90 and 24000<=ms<=108000 and 9000<=d<=26000
def total(i):return tuple(map(sum,zip(*pairs[i::2])))
base=total(0);candidate=total(1)
for q in (base,candidate):
 l,ms,d,g=q
 print(q,round(l/144,4),round(ms/36000,3),round(d/36,2),round((ms/1000+d/385)/36,3),round(score(*q)/36000,3))
print('wins LH time dist combined', [sum(x[i]>y[i] if i==0 else x[i]<y[i] for x,y in zip(pairs[1::2],pairs[::2])) for i in range(3)],sum(score(*x)>score(*y) for x,y in zip(pairs[1::2],pairs[::2])))
promote=candidate[0]>=.95*144 and score(*candidate)>score(*base)
print('promote',promote,winner)
(b/'stage3b_candidate.lua').write_text(export(winner))
(b/'stage3b_summary.json').write_text(json.dumps(dict(winner=winner,params=arms[winner-1],train=train,blocks=pairs,base=base,candidate=candidate,promote=promote),indent=2))

