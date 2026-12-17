from pathlib import Path
import subprocess,os,json,gzip,shutil,bz2,zstandard,concurrent.futures as cf
L=Path('local')
D=L/'games'
O=L/'creeps'
O.mkdir(exist_ok=True)
def build():
 root=L/'src'
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=root).decode()
 key='state.PositionTrack = append(state.PositionTrack, trackRow(state, state.TrackNext))'
 assert src.count(key)==1
 src=src.replace(key,key+'''
                var line strings.Builder
                fmt.Fprintf(&line,"U %d",state.TrackNext)
                for _,c:=range state.LaneCreeps {
                    team:=1
                    if c.radiant {team=0}
                    fmt.Fprintf(&line," %d %d %d %d %d",c.idx,c.lane,team,int(c.x),int(c.y))
                }
                fmt.Fprintln(os.Stderr,line.String())''')
 f=O/'units.go'
 f.write_text(src,encoding='utf8')
 overlay=O/'overlay.json'
 overlay.write_text(json.dumps({'Replace':{str((root/'main.go').resolve()):str(f.resolve())}}))
 subprocess.run([str((L/'go/bin/go.exe').resolve()),'build','-overlay',str(overlay.resolve()),'-o','../units.exe','.'],cwd=root,check=True)
def replay(k):
 out=O/f'{k}.gz'
 if out.exists():return
 raw=D/f'{k}.raw';dem=O/f'{k}.dem'
 try:
  with raw.open('rb') as f:op=bz2.open if f.read(3)==b'BZh' else zstandard.open
  with op(raw) as a,dem.open('wb') as b:shutil.copyfileobj(a,b)
  r=subprocess.run([L/'units.exe',dem],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,GOMAXPROCS='2'),check=True)
  rows=[x[2:] for x in r.stderr.splitlines() if x.startswith(b'U ')]
  n=json.loads((D/f'{k}.json').read_bytes())['durationSeconds']
  assert len(rows)>=n and int(rows[n-1].split()[0])==n-1,(k,n,len(rows))
  with gzip.open(out.with_suffix('.tmp'),'wb',compresslevel=2) as f:f.write(b'\n'.join(rows[:n]))
  out.with_suffix('.tmp').replace(out)
  print(k,n)
 finally:dem.unlink(missing_ok=True)
if __name__=='__main__':
 build()
 with cf.ThreadPoolExecutor(6) as ex:list(ex.map(replay,[k for i,h,k in json.load(open('pilot/selection.json'))]))
