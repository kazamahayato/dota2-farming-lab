from units import *
O=L/'micro';O.mkdir(exist_ok=True)
def build_micro():
 root=L/'src'
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=root).decode()
 key='for t := state.entityActual(); float64(state.TrackNext) <= t; state.TrackNext++ {'
 assert src.count(key)==1
 src=src.replace('TrackNext     int','MicroNext int\n TrackNext     int')
 src=src.replace(key,'''if now:=state.entityActual(); now>=float64(state.MicroNext)/5 && now<1201 {
                state.MicroNext=int(now*5)+1
                var line strings.Builder
                fmt.Fprintf(&line,"U %.4f",now)
                for i:=0;i<10;i++{
                    h:=state.Parser.FindEntity(state.Players[i].TPHeroEnt)
                    if h==nil || state.LifePrev[i]!=0 {fmt.Fprint(&line," -1 -1");continue}
                    x,_:=h.GetUint64("CBodyComponent.m_cellX")
                    y,_:=h.GetUint64("CBodyComponent.m_cellY")
                    p:=cellFine(h,x,y)
                    fmt.Fprintf(&line," %.3f %.3f",p[0],p[1])
                }
                for _,c:=range state.LaneCreeps{
                    u:=state.Parser.FindEntity(c.idx)
                    if u==nil {continue}
                    hp,_:=u.GetInt32("m_iHealth")
                    mx,_:=u.GetInt32("m_iMaxHealth")
                    if hp<=0 {continue}
                    team:=1
                    if c.radiant {team=0}
                    xy:=cellFine(u,uint64(c.x),uint64(c.y))
                    fmt.Fprintf(&line," %d %d %.3f %.3f %d %d",c.idx,team,xy[0],xy[1],hp,mx)
                }
                fmt.Fprintln(os.Stderr,line.String())
            }
            '''+key)
 f=O/'main.go';f.write_text(src,encoding='utf8')
 overlay=O/'overlay.json';overlay.write_text(json.dumps({'Replace':{str((root/'main.go').resolve()):str(f.resolve())}}))
 subprocess.run([str((L/'go/bin/go.exe').resolve()),'build','-overlay',str(overlay.resolve()),'-o','../micro.exe','.'],cwd=root,check=True)
def replay_micro(k):
 out=O/f'{k}.gz'
 if out.exists():return
 raw=D/f'{k}.raw';dem=O/f'{k}.dem'
 try:
  with raw.open('rb') as f:op=bz2.open if f.read(3)==b'BZh' else zstandard.open
  with op(raw) as a,dem.open('wb') as b:shutil.copyfileobj(a,b)
  r=subprocess.run([L/'micro.exe',dem],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,GOMAXPROCS='2'),check=True)
  lines=[x[2:] for x in r.stderr.splitlines() if x.startswith(b'U ')]
  assert len(lines)>5500,(k,len(lines))
  with gzip.open(out.with_suffix('.tmp'),'wb',compresslevel=1) as f:f.write(b'\n'.join(lines))
  out.with_suffix('.tmp').replace(out);print(k,len(lines))
 finally:dem.unlink(missing_ok=True)
if __name__=='__main__':
 build_micro()
 with cf.ThreadPoolExecutor(6) as ex:list(ex.map(replay_micro,[k for i,h,k in json.load(open('pilot/selection.json'))]))
