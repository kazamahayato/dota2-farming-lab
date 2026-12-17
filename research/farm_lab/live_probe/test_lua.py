"""Exercise the unedited addon's control flow against a Lua mock. Never launches the game."""
from pathlib import Path
import sys, tempfile, threading, urllib.request, json, csv, math
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
import listener
stub="""
function print(...) end
DOTA_GAMERULES_STATE_PRE_GAME=7
DOTA_GAMERULES_STATE_POST_GAME=9
DOTA_UNIT_ORDER_MOVE_TO_POSITION=1
function Vector(x,y,z)
 local v={x=x,y=y,z=z}
 function v:Length2D() return math.sqrt(self.x*self.x+self.y*self.y) end
 return setmetatable(v,{__add=function(a,b)return Vector(a.x+b.x,a.y+b.y,a.z+b.z)end,
 __sub=function(a,b)return Vector(a.x-b.x,a.y-b.y,a.z-b.z)end})
end
function GetGroundPosition(p,u)return p end
function ExecuteOrderFromTable(o)
 assert(o.OrderType==1 and o.UnitIndex==123 and issued==nil)
 issued=o.Position
end
hero={}
function hero:IsNull()return false end
function hero:IsAlive()return true end
function hero:GetUnitName()return "npc_dota_hero_antimage" end
function hero:GetAbsOrigin()return Vector(X,Y,0) end
function hero:GetHealth()return HP end
function hero:GetMana()return MP end
function hero:entindex()return 123 end
PlayerResource={}
function PlayerResource:GetSelectedHeroEntity(i)return hero end
function PlayerResource:GetPlayerCount()return 1 end
function PlayerResource:GetGold(id)return 0 end
GameRules={}
function GameRules:GetGameModeEntity() return self end
function GameRules:SetCustomGameForceHero(s) end
function GameRules:SetCustomGameSetupAutoLaunchDelay(t) end
function GameRules:SetHeroSelectionTime(t) end
function GameRules:SetStrategyTime(t) end
function GameRules:SetShowcaseTime(t) end
function GameRules:SetPreGameTime(t) end
function GameRules:SetContextThink(n,func,dt) tick_test=func end
function GameRules:State_Get() return 7 end
function GameRules:IsGamePaused()return false end
function GameRules:GetGameTime()return 0 end
function CreateHTTPRequestScriptVM(method,url)
 local request={}
 function request:SetHTTPRequestRawPostBody(mime,body)self.body=body end
 function request:SetHTTPRequestAbsoluteTimeoutMS(t)end
 function request:Send(cb)cb({StatusCode=200,Body=post(self.body)})end
 return request
end
"""
def check():
    source=(BASE/'addon_game_mode.lua').read_text(encoding='utf-8-sig')
    rows=[r for r in csv.DictReader((BASE/'opening_examples.csv').open()) if r['fold']=='0']
    with tempfile.TemporaryDirectory() as tmp,listener.HTTPServer(('127.0.0.1',0),listener.Bridge) as http:
        listener.LOG=Path(tmp)/'offline.jsonl'
        def post(body):
            req=urllib.request.Request(f'http://127.0.0.1:{http.server_port}/farm/v1',data=body.encode())
            with urllib.request.urlopen(req,timeout=3) as resp:return resp.read().decode()
        server=threading.Thread(target=http.serve_forever,daemon=True)
        server.start()
        for row in rows:
            x,y,hp,mp=[float(row[k]) for k in ['x','y','hp','mana']]
            lua=LuaRuntime(unpack_returned_tuples=True)
            g=lua.globals();g.X=x;g.Y=y;g.HP=hp;g.MP=mp;g.post=post
            lua.execute(stub);lua.execute(source);g.Activate()
            http.origin=http.goal=None;http.done=False
            for _ in range(3):g.tick_test()
            target=listener.policy.predict(x,y,hp,mp)[0]
            assert g.issued and abs(g.issued.x-x-target[0])<.001 and abs(g.issued.y-y-target[1])<.001
            g.tick_test();assert not http.done
            g.X=g.issued.x;g.Y=g.issued.y;g.tick_test()
            assert http.done and g.tick_test() is None
        http.shutdown();server.join()
        print('Lua mock + HTTP + policy + move order =',len(rows),'pass. Game not used.')
if __name__=='__main__':check()

