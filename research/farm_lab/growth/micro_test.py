from pathlib import Path
import sys
b=Path(__file__).resolve().parent
sys.path.insert(0,str(b.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
s=(b/'stack_game.lua').read_text(encoding='utf-8-sig')
s=s.replace('local function audit(z,u,kill)',r'''
local logrows={}
local function flushdata()
 if not CreateHTTPRequestScriptVM then print('MICRO NO HTTP') return end
 local req=CreateHTTPRequestScriptVM('POST','http://127.0.0.1:28476/farmhit')
 req:SetHTTPRequestRawPostBody('text/plain',table.concat(logrows,'\n'))
 req:Send(function(q) print('MICRO STATUS '..tostring(q.StatusCode)) end)
end
local function audit(z,u,kill,hit)''')
s=s.replace(' r.last=t\n if kill then r.n',r'''
 local bag={}
 for i=0,5 do local obj=z.h:GetItemInSlot(i) if obj then table.insert(bag,obj:GetAbilityName():sub(6)) end end
 local pos=u:GetAbsOrigin()
 logrows[#logrows+1]=string.format('%d %.3f %d %s %d %s %d %d %.0f %.0f %.0f %.0f %.2f %d %d',#runs,t,z.h:GetLevel(),table.concat(bag,','),u:entindex(),u:GetUnitName():sub(18),kill and 1 or 0,u:GetHealth(),p.x,p.y,pos.x,pos.y,hit and hit.damage or 0,hit and hit.entindex_inflictor_const or -1,u:GetMaxHealth())
 if not r.spec then r.spec={} r.hits={} r.lvl=z.h:GetLevel() r.bag=table.concat(bag,',') end
 if kill then r.spec[#r.spec+1]=u:GetUnitName():sub(18) else
 if not r.hit or t-r.hit>.15 then r.hits[#r.hits+1]=string.format('%.0f',100*(t-r.t)) end
 end
 r.last=t
 if kill then r.n''')
s=s.replace('audit(z,EntIndexToHScript(a.entindex_victim_const),false)','audit(z,EntIndexToHScript(a.entindex_victim_const),false,a)')
s=s.replace('   print("DUO DONE',r'''   for j,r in ipairs(runs) do print(string.format('MU %d %.1f %d %s %s %s',j,r.t,r.lvl,r.bag,table.concat(r.spec,','),table.concat(r.hits,','))) end
   local ok,err=pcall(flushdata)
   print('MICRO '..tostring(ok)..' '..tostring(err)..' '..#logrows)
   print("DUO DONE''')
assert 'logrows[#logrows+1]' in s and 'pcall(flushdata)' in s
LuaRuntime().execute(s)
p=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons')
v=p/'farm_hitcheck/scripts/vscripts'
v.mkdir(exist_ok=True,parents=True)
(v.parent.parent/'addoninfo.txt').write_bytes((p/'farm_stack/addoninfo.txt').read_bytes())
(v/'farm_partner.lua').write_text('function Spawn() end')
(v/'addon_game_mode.lua').write_text(s,encoding='ascii')
from http.server import HTTPServer,BaseHTTPRequestHandler
import time
class Handler(BaseHTTPRequestHandler):
 def do_POST(self):
  n=int(self.headers['Content-Length'])
  if self.path!='/farmhit' or not 10<n<1000000:return self.send_error(400)
  body=self.rfile.read(n)
  (b/f'micro_{int(time.time())}.txt').write_bytes(body)
  self.send_response(200);self.end_headers();self.wfile.write(b'ok')
server=HTTPServer(('127.0.0.1',28476),Handler)
server.timeout=480
for _ in range(3):server.handle_request()
