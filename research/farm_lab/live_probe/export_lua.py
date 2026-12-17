"""Export the fitted opening policy. Offline parity check uses Lua 5.1."""
from policy import Policy,HERE
from pathlib import Path
import sys,csv,hashlib,json
sys.path.insert(0,str(HERE.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
def export():
    policy=Policy()
    tag=hashlib.sha256((HERE/'opening.npz').read_bytes()).hexdigest()[:10]
    lines=['local modelID="'+tag+'"','local examples={']
    for s,a,m in zip(policy.states,policy.actions,policy.games):
        lines.append('{'+','.join(format(float(v),'.17g') for v in [*s,*a])+','+str(int(m))+'},')
    lines.append('}')
    lines.append((HERE/'predict.lua').read_text(encoding='utf-8-sig'))
    model='\n'.join(lines)
    runtime=LuaRuntime(unpack_returned_tuples=True)
    predict=runtime.execute(model+'\nreturn predict')
    data=[r for r in csv.DictReader((HERE/'opening_examples.csv').open()) if r['fold']=='0']
    matches=0
    for r in data:
        state=tuple(float(r[k]) for k in ['x','y','hp','mana'])
        a,_=policy.predict(*state)
        result=predict(*state)
        assert a==list(result[:2]),(a,result)
        matches+=1
    code=model+'\n'+(HERE/'runtime.lua').read_text(encoding='utf-8-sig')
    runtime.execute(code)
    print(tag,'parity',matches,'first state',predict(-7104,-6038,620,219))
    dest=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_lab_probe/scripts/vscripts/addon_game_mode.lua')
    old=dest.read_text(encoding='utf8').strip()
    assert old.startswith('-- Local custom-game smoke test') or old.startswith('local modelID=')
    (HERE/'deployed.lua').write_text(code,encoding='ascii')
    dest.write_bytes((HERE/'deployed.lua').read_bytes())
    assert dest.read_bytes()==(HERE/'deployed.lua').read_bytes()
    (HERE/'parity.json').write_text(json.dumps(dict(model=tag,examples=len(policy.games),checked=matches,match=matches),indent=2))
if __name__=='__main__':export()
