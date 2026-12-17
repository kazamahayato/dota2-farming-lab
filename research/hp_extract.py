from units import *
O=L/'lanehp';O.mkdir(exist_ok=True)
def build():
 root=L/'src'
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=root).decode()
 key='state.PositionTrack = append(state.PositionTrack, trackRow(state, state.TrackNext))'
 assert src.count(key)==1
 src=src.replace(key,key+'''
                var line strings.Builder
                fmt.Fprintf(&line,"P %d",state.TrackNext)
                for _,c:=range state.LaneCreeps{
                    team:=1
                    if c.radiant {team=0}
                    fmt.Fprintf(&line," %d %d %d %.2f %.2f %d %d %d",c.idx,c.lane,team,c.hx,c.hy,c.hp,c.mx,c.siege)
                }
                fmt.Fprintln(os.Stderr,line.String())''')
 key='type laneCreep struct {'
 src=src.replace(key,key+'''
    hp,mx int32
    hx,hy float64
    siege int''')
 key='c.x, c.y = float64(cx), float64(cy)'
 assert src.count(key)==1
 src=src.replace(key,key+'''
    f:=cellFine(e,cx,cy)
    c.hx,c.hy=f[0],f[1]
    if e.GetClassName()=="CDOTA_BaseNPC_Creep_Siege" {c.siege=1}
    hp,_:=e.GetInt32("m_iHealth")
    mx,_:=e.GetInt32("m_iMaxHealth")
    if hp!=c.hp || mx!=c.mx {
        fmt.Fprintf(os.Stderr,"U %.4f %d %d %d %d %.2f %.2f\\n",s.entityActual(),idx,c.hp,hp,mx,c.hx,c.hy)
    }
    c.hp,c.mx=hp,mx''')
 key='logType := m.GetType()'
 assert src.count(key)==1
 src=src.replace(key,key+'''
        if logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DAMAGE {
            name:=state.LookupName(m.GetTargetName())
            if isLaneCreepName(name){
                atk:=state.LookupName(m.GetAttackerName())
                i:=state.damageOwner(m,atk)
                fmt.Fprintf(os.Stderr,"A %.4f %d %t %s %s %d %d %.1f %.1f\\n",actualTime,i,m.GetIsAttackerIllusion(),name,atk,m.GetValue(),m.GetHealth(),m.GetLocationX(),m.GetLocationY())
            }
        }''')
 f=O/'main.go';f.write_text(src,encoding='utf8')
 overlay=O/'overlay.json';overlay.write_text(json.dumps({'Replace':{str((root/'main.go').resolve()):str(f.resolve())}}))
 subprocess.run([str((L/'go/bin/go.exe').resolve()),'build','-overlay',str(overlay.resolve()),'-o','../lanehp.exe','.'],cwd=root,check=True)
def parse(k):
 out=O/f'{k}.gz'
 if out.exists():return
 raw=D/f'{k}.raw';dem=O/f'{k}.dem'
 try:
  with raw.open('rb') as f:op=bz2.open if f.read(3)==b'BZh' else zstandard.open
  with op(raw) as a,dem.open('wb') as b:shutil.copyfileobj(a,b)
  r=subprocess.run([L/'lanehp.exe',dem],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,GOMAXPROCS='2'),check=True)
  lines=[l for l in r.stderr.splitlines() if l.startswith((b'P ',b'A ',b'U '))]
  assert len(lines)>500
  with gzip.open(out.with_suffix('.tmp'),'wb',compresslevel=2) as f:f.write(b'\n'.join(lines))
  out.with_suffix('.tmp').replace(out)
  print(k,len(lines),flush=True)
 finally:dem.unlink(missing_ok=True)
if __name__=='__main__':
 build()
 with cf.ThreadPoolExecutor(6) as ex:list(ex.map(parse,[k for i,h,k in json.load(open('pilot/selection.json'))]))
