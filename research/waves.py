from units import *
O=L/'waves';O.mkdir(exist_ok=True)
def build():
 root=L/'src'
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=root).decode()
 key='tiers := campTiers(state)'
 assert src.count(key)==1
 src=src.replace(key,key+'''
    for _,n:=range state.NeutDeaths {
        if n.owner>=0 {fmt.Fprintf(os.Stderr,"N %.4f %d %s\\n",n.t,n.owner,n.species)}
    }
    for j,d:=range campKills(state) {
        if d.owner<0 {continue}
        l:=state.SpawnLives[j]
        p:=state.CampSpawners[l.camp]
        fmt.Fprintf(os.Stderr,"W %.4f %d %.2f %.0f %.0f %.0f %.0f %d %s\\n",d.t,d.owner,l.woke,p[0],p[1],l.kx,l.ky,d.gold,l.species)
    }''')
 key='s.LaneCreeps[idx] = c'
 src=src.replace(key,key+'''
        fmt.Fprintf(os.Stderr,"S %.4f %d %d %t\\n",s.entityActual(),idx,c.lane,c.radiant)''')
 f=O/'main.go';f.write_text(src,encoding='utf8')
 overlay=O/'overlay.json';overlay.write_text(json.dumps({'Replace':{str((root/'main.go').resolve()):str(f.resolve())}}))
 subprocess.run([str((L/'go/bin/go.exe').resolve()),'build','-overlay',str(overlay.resolve()),'-o','../waves.exe','.'],cwd=root,check=True)

def wave(k):
 out=O/f'{k}.txt'
 if out.exists():return
 raw=D/f'{k}.raw';dem=O/f'{k}.dem'
 try:
  with raw.open('rb') as f:op=bz2.open if f.read(3)==b'BZh' else zstandard.open
  with op(raw) as a,dem.open('wb') as b:shutil.copyfileobj(a,b)
  r=subprocess.run([L/'waves.exe',dem],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,GOMAXPROCS='2'),check=True)
  lines=[x for x in r.stderr.splitlines() if x.startswith((b'N ',b'W ',b'S '))]
  assert len(lines)>500
  out.write_bytes(b'\n'.join(lines));print(k,len(lines))
 finally:dem.unlink(missing_ok=True)
if __name__=='__main__':
 build()
 with cf.ThreadPoolExecutor(6) as ex:list(ex.map(wave,[k for i,h,k in json.load(open('pilot/selection.json'))]))
