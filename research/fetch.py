from candidates import *
import os,shutil,subprocess,zstandard,bz2,threading
D=L/'games';D.mkdir(exist_ok=True)
def file(k,ext):return D/f'{k}.{ext}'
def download(k):
 raw=file(k,'raw')
 if raw.exists():return
 if k==9143833635:os.link(L/'game.bz2',raw);return
 url=get(k,'')['replay_url']
 assert url.startswith('http://replay') and ('.valve.net/570/' in url or '.dota2.com.cn/570/' in url)
 with requests.get(url,stream=True,timeout=(8,35)) as r:
  r.raise_for_status()
  with file(k,'part').open('wb') as f:
   for block in r.iter_content(262144):f.write(block)
 if file(k,'part').stat().st_size<1000000:raise ValueError('small')
 file(k,'part').replace(raw)
def parse(k):
 dem=file(k,'dem')
 try:
  with file(k,'raw').open('rb') as f:head=f.read(4)
  op=bz2.open if head[:3]==b'BZh' else zstandard.open
  with op(file(k,'raw')) as src,dem.open('wb') as dst:
   if src.read(8)!=b'PBDEMS2\0':raise ValueError('format')
   dst.write(b'PBDEMS2\0');shutil.copyfileobj(src,dst)
  with file(k,'tmp').open('wb') as f:
   r=subprocess.run(['local/gold.exe',dem],stdout=f,stderr=subprocess.PIPE,env=dict(os.environ,GOMAXPROCS='2'),timeout=150,check=True)
  m=json.loads(file(k,'tmp').read_bytes())
  assert int(m['id'])==k and len(m['players'])==10
  file(k,'csv').write_bytes(b't,slot,reason,gold\n'+b''.join(x[2:]+b'\n' for x in r.stderr.splitlines() if x.startswith(b'G,')))
  file(k,'tmp').replace(file(k,'json'))
  print('OK',k,[(p['heroId'],p['position'],p['lane']) for p in m['players'] if p['heroId'] in H])
 finally:dem.unlink(missing_ok=True)
def task(k):
 try:
  if not file(k,'json').exists():
   download(k)
   with sem:parse(k)
 except Exception as e:print('ERR',k,str(e)[:135]);file(k,'fail').write_text(str(e)[:135])
sem=threading.Semaphore(4)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(10) as ex:
  list(ex.map(task,[9143833635,9143076130,9142926585,9142782450,9141360357,9141150613,9141027679,9140471389,9138853611]))
