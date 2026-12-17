from orders import *
import json
b=Path(__file__).resolve().parent
base=(b/'build.py').read_text(encoding='utf-8-sig')
exec(base[:base.index('act=')])
def attach(s,r):
 a=trace(r)
 idx={v['id']:i+1 for i,v in enumerate(r['units'])}
 assert not a.queued.any() and a.tick.is_monotonic_increasing
 s.update(cmd=[[max(0,k.dt),k.order,idx[k.target] if k.target else 0,k.wx,k.wy] for k in a.itertuples()],sec=r['sec'],finish=r['end'])
 print(r['match'],r['t'],len(a),sum(a.order==4))
act=(b/'replay.lua').read_text(encoding='utf-8-sig')
hook=hook.replace('active.hits=active.hits+1','active.hits=active.hits+1 active.first=active.first or time()-active.t').replace('active.dead=active.dead+1','active.fd=active.fd or time()-active.t active.dead=active.dead+1')
run=(b/'run.lua').read_text(encoding='utf-8-sig').replace('local z={ids={}', 'local z={i=1,skip=0,ids={}').replace('phase="play"','''assert(bad==0 and delta<1 and math.abs(h:GetAgility()-s.agi)<.2 and math.abs(h:GetAverageTrueAttackDamage(nil)-s.dmg)<1 and h:GetLevel()==s.lvl,"setup")
 phase="play"''').replace('if z.dead==4 or t-z.t>28 then','dispatch(z,s,t)\n  if (z.dead==4 and z.cut) or t-z.t>28 then').replace('elseif t-z.t>=.10 then act(z,t,h,units) end','end')
run=run[:run.index('  local line=')]+'''  local line=string.format("R %02d LH%d D%d E%d HIT%d F%.2f K%.2f T%.2f XY%d S%d",n,z.cut,z.cd,h:GetLastHits()-z.lh,z.hits,z.first or -1,z.fd or -1,(z.ms or -1000)/1000,math.floor(z.off+.5),z.skip)
  print(line)
  lines[#lines+1]=line
'''+run[run.index('  active=nil clear()'):]
tail=base[base.index('for team in'):]
tail=tail[:tail.index(' if team==3:')]+tail[tail.index(' for r in sorted'):]
tail=tail.replace("r['match']=='9147167777'","r['match'] in ('9147167777','9143741984')").replace(" if team==3:cases.append(pro)","  attach(cases[-1],r)\n (b/f'commands{team}.json').write_text(json.dumps(cases,indent=1))")
tail='\n'.join(line for line in tail.splitlines() if not line.startswith(' if team==3:')).replace("(b/'run.lua').read_text(encoding='utf-8-sig')","run").replace('farm_wave_check','farm_wave_orders').replace('Farm wave check','Farm wave orders')
exec(tail)

