"""Validate the local trace and export the learned operating point for single-player deployment."""
import sys,hashlib,re,json
from analyze import read,B,verify
import pandas as pd
p=sys.argv[1] if len(sys.argv)>1 else 'trace.txt'
from pathlib import Path
if p.endswith('.csv'):
 d,result=verify(pd.read_csv(p))
 assert result['train_count']==[7,7,7,11] and result['train_reward']==[587,545,549,1146]
 assert list(d[d.phase=='train'].groupby('arm').lh.sum())==[15,13,13,29]
 assert [result[x] for x in ['selected','base_lh','base_gold','test_lh','test_gold']]==[4,19,787,26,1037]
 result['source']='Local game console transcription, checked against RL ARM and RL END'
else:
 raw=Path(p).read_text(encoding='utf8',errors='replace')
 records=re.findall(r'(?m)\bRL (?:W |BOOT|WARM |READY |START |PICK |ARM |END |ERROR )[^\n\r]*',raw)
 assert records
 last=next(i for i in reversed(range(len(records))) if records[i].startswith('RL START '))
 records=records[last:]
 assert 'RL END ' in records[-1] and not any('ERROR' in r for r in records)
 log='\n'.join(dict.fromkeys(records))+'\n'
 d,result=read(log)
 assert 'RL END 56 winner {selected} base {base_lh} {base_gold} test {test_lh} {test_gold}'.format(**result) in log
model=(B.parent/'micro_bc/micro_controller.lua').read_text(encoding='ascii')
from sys import path
path.insert(0,str(B.parents[1]/'local/farm_extract/lua_check'))
from lupa.lua51 import LuaRuntime
lua=LuaRuntime(unpack_returned_tuples=True)
entries=re.search(r'local arms=(.*)',(B/'train.lua').read_text(encoding='utf8'))[1]
par=lua.execute(model.rsplit('return micro_controller',1)[0]+'return '+entries)
result['arms']=[list(par[i].values()) for i in range(1,5)]
i=result['selected']
timing,delay,lethal=result['arms'][i-1]
footer=f'micro_gates.last1={{{timing},{delay}}}\nmicro_weights.limits.lethal1={lethal}\nreturn micro_controller\n'
out=model.rsplit('return micro_controller',1)[0]+footer
assert lua.execute(out).tick
result['policy_sha256']=hashlib.sha256(out.encode('ascii')).hexdigest()
(B/'last_hit_selected.lua').write_bytes(out.encode('ascii'))
(B/'result.json').write_text(json.dumps(result,indent=2),encoding='utf8')
if not p.endswith('.csv'):(B/'trace.txt').write_text(log,encoding='utf8')
d.to_csv(B/'waves.csv',index=False)

