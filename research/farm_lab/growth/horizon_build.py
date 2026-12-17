from pathlib import Path
import json,sys
b=Path(__file__).resolve().parent
def read(f):return (b/f).read_text(encoding='utf-8-sig')
base=read('two_build.py')
s=read('two_game.lua')
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
model=json.loads(read('two01_summary.json'))['approx_model_n_gold_seconds']
warm='R.model={'+','.join('%s={n=%s,g=%s,s=%s}'%(k,*v) for k,v in model.items())+'}\n'
s=s[:s.index('local function upload(')]+s[s.index('local function tag('):]
s=s.replace(' if #R.rows%8==0 then pcall(upload,"P,"..R.n) end','').replace(' pcall(upload,line)','')
s=s.replace('local function choose(',warm+read('horizon.lua')+'\nlocal function choose(')
s=s.replace('units={},size=0,d=1e9,hp=0','units={},group={},size=0,d=1e9,hp=0').replace('a.units[id]=true a.size','a.group[#a.group+1]=u a.units[id]=true a.size')
s=s[:s.index(' local first,second,score')]+''' local first,second=route(z,t,p,targets,ab)
 local explore=0
 if not second then R.single=R.single+1 end
'''+s[s.index(' local roll=-1'):]
s=s.replace(' local selected=z.dir==1',' if z.dir==1 and observe(z,t,p,list) then return end\n local selected=z.dir==1')
s=s.replace('if mode=="go" and dist(p,dest)>820','if mode=="go" and (z.dir<0 or (R.active and R.active.useBlink)) and dist(p,dest)>820')
s=s.replace('    z.blink=t','    if z.dir==1 then R.active.useBlink=false end\n    z.blink=t')
s=s.replace(' finish(z,t)\n local line=', ''' finish(z,t)
 for _,r in ipairs(R.rows) do print("TRAIN "..r) end
 reportH()
 local line=''')
s=s.replace(' if state<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or not getH() then return .1 end',' if state<DOTA_GAMERULES_STATE_GAME_IN_PROGRESS or not getH() then return .1 end')
road='local road={'+','.join('{'+l+'}' for l in read('road_top.csv').splitlines())+'}\n'
s=s.replace('local function observe(',road+read('front.lua')+'\nlocal function observe(')
s=s.replace(' local b=z.h:FindAbilityByName',' forecast(t,list)\n local b=z.h:FindAbilityByName')
s=s.replace('  elseif a.kind=="L" and top(a.p) then laneSeen=true end','''  elseif a.kind=="L" and top(a.p) then
   laneSeen=true
   if H.front and a.units[H.front] and side(z,H.meet)>0 then
    a.p=H.meet a.eta=H.eta H.used=(H.used or 0)+1
   end
  end''')
s=s.replace('local eta=30-t%30','local eta=H.eta').replace('if laneSeen then eta=math.max(eta,19) end','if laneSeen or H.front then eta=eta+30 end')
s=s.replace('if eta<horizon then opts[#opts+1]={p=xy(z.home)','if eta<horizon and side(z,H.meet)>0 then opts[#opts+1]={p=H.meet')
s=s.replace('start-(a.after or 0)-5','start-(a.after or a.eta or 0)-5')
s=s.replace('  if creep and best<=near then','''  if creep and best<=near and n==0 and selected and H.front and selected.units[H.front] and H.eta>0 and side(z,H.meet)>0 and dist(p,H.meet)>650 then
   mode="go" dest=H.meet
  elseif creep and best<=near then''')
s=s.replace(' for i=1,#H.routes do print(H.routes[i]) end',''' for i=1,#H.routes do print(H.routes[i]) end
 print("FORECAST "..(H.used or 0))
 if AppendToLogFile then
  local ok=pcall(AppendToLogFile,"farm_horizon01.log",table.concat(R.rows,"\\n").."\\n"..table.concat(H.routes,"\\n").."\\n")
  print("LOG "..tostring(ok))
 end''')
exec(base[base.index('LuaRuntime().execute(s)'):].replace('farm_two','farm_horizon').replace('two_game.lua','horizon_game.lua'))

