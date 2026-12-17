from units import *
O=L/'life';O.mkdir(exist_ok=True)
def build():
 root=L/'src'
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=root).decode()
 key='tiers := campTiers(state)'
 assert src.count(key)==1
 src=src.replace(key,key+'''
    for _,l:=range state.SpawnLives {
        if l.camp<0 || l.summoned || l.woke<=0 {continue}
        p:=state.CampSpawners[l.camp]
        end:=l.killed
        if end==0 {end=l.died}
        fmt.Fprintf(os.Stderr,"V %.0f %.0f %.4f %.4f %s\\n",p[0],p[1],l.woke,end,l.species)
    }''')
 f=O/'main.go';f.write_text(src,encoding='utf8')
 overlay=O/'overlay.json';overlay.write_text(json.dumps({'Replace':{str((root/'main.go').resolve()):str(f.resolve())}}))
 subprocess.run([str((L/'go/bin/go.exe').resolve()),'build','-overlay',str(overlay.resolve()),'-o','../life.exe','.'],cwd=root,check=True)

def wave(k):
 out=O/f'{k}.txt'
 if out.exists():return
 raw=D/f'{k}.raw';dem=O/f'{k}.dem'
 try:
  with raw.open('rb') as f:op=bz2.open if f.read(3)==b'BZh' else zstandard.open
  with op(raw) as a,dem.open('wb') as b:shutil.copyfileobj(a,b)
  r=subprocess.run([L/'life.exe',dem],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,GOMAXPROCS='2'),check=True)
  lines=[x for x in r.stderr.splitlines() if x.startswith(b'V ')]
  assert len(lines)>80
  out.write_bytes(b'\n'.join(lines));print(k,len(lines))
 finally:dem.unlink(missing_ok=True)
if __name__=='__main__':
 build()
 with cf.ThreadPoolExecutor(6) as ex:list(ex.map(wave,[k for i,h,k in json.load(open('pilot/selection.json'))]))
