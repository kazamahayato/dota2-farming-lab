from legend_windows import *
import os,subprocess,concurrent.futures
orig={a[0]:(a[4],a[5]) for a in games()}
def prepare(m):
 path=cache/(m+'.full')
 if not path.exists():
  if m in orig:raw,slot=orig[m]
  else:
   raw=cache/'extra'/(m+'.raw')
   slot=next(i for i,p in enumerate(json.loads(raw.with_suffix('.json').read_bytes())['players']) if p['hero_id']==1)
  with path.with_suffix('.tmp').open('wb') as f:subprocess.run([cache/'pair.exe',raw],env=dict(os.environ,LAB_SLOT=str(slot),LIGHT='0',GOMAXPROCS='2'),stdout=f,check=True,stderr=subprocess.DEVNULL)
  path.with_suffix('.tmp').replace(path)
 data(m,True)
 print(m,flush=True)
if __name__=='__main__':
 ms=[p.stem for p in sorted(cache.glob('*.lite')) if rank(p.stem)=='传奇' and any(b-a>=40 for a,b in windows(p.stem))]
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(prepare,ms))
