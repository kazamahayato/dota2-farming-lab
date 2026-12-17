from legend_cases import *
import inspect,blind_route as br
src=inspect.getsource(br.plan).split('        ans=vm.execute')[0]
exec(src.replace('def plan(','def snapshots(')+'''        yield t,x,y,cd,atk,interval,vm.table_from(rows,recursive=True)
''')
def engine(speed):
 code=br.lua.replace('math.min(60,1200-t)','40').replace('local function search(timed)','local function search(timed,order)').replace('if (not stay or','if (not order or not order[depth] or order[depth]==j) and (not stay or').replace(' local best=search(enableTempo)',''' _G.pool=opts
 _G.replay=function(order) return search(enableTempo,order) end
 local best=search(enableTempo)
 _G.auto=best''')
 i=code.index('local function route')
 return code[:i]+code[i:].replace('335',str(speed))
def run(speed=335):
 code=engine(speed)
 for m,ts in cases():
  a=data(m)
  for args in snapshots(m,cache/(m+'.fulldata'),ts,True):
   t=args[0];g=vm.globals();g.pool=None;g.auto=None
   vm.execute(code)(*args)
   if not g.auto:continue
   opts=list(g.pool.items())
   yield m,t,a,g,opts
if __name__=='__main__':
 for m,t,a,g,opts in run():
  print(m,t,g.auto.path,round(g.auto.g),' '.join(o.id+'='+str(int(o.gain)) for j,o in opts))
