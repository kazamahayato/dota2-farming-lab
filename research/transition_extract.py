from units import *
O=L/'transition';O.mkdir(exist_ok=True)
def build():
 root=L/'src'
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=root).decode()
 key='logType := m.GetType()'
 assert src.count(key)==1
 src=src.replace(key,key+'''
        if logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DEATH || logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DAMAGE {
            name:=state.LookupName(m.GetTargetName())
            if isNeutralCreepName(name)||isLaneCreepName(name){
                atk:=state.LookupName(m.GetAttackerName())
                i:=state.damageOwner(m,atk)
                if i>=0 && i<10{
                    fmt.Fprintf(os.Stderr,"A %.4f %d %t %t %s %s %d\\n",actualTime,i,logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DEATH,m.GetIsAttackerIllusion(),name,atk,m.GetValue())
                }
            }
        }''')
 key='for t := state.entityActual(); float64(state.TrackNext) <= t; state.TrackNext++ {'
 assert src.count(key)==1
 src=src.replace('TrackNext     int','ProbeNext int\n TrackNext     int')
 src=src.replace(key,'''if now:=state.entityActual();now>=float64(state.ProbeNext)/5 {
                state.ProbeNext=int(now*5)+1
                var line strings.Builder
                fmt.Fprintf(&line,"P %.4f",now)
                for i:=0;i<10;i++{
                    h:=state.Parser.FindEntity(state.Players[i].TPHeroEnt)
                    if h==nil||state.LifePrev[i]!=0{fmt.Fprint(&line," -1 -1");continue}
                    x,_:=h.GetUint64("CBodyComponent.m_cellX")
                    y,_:=h.GetUint64("CBodyComponent.m_cellY")
                    p:=cellFine(h,x,y)
                    fmt.Fprintf(&line," %.3f %.3f",p[0],p[1])
                }
                fmt.Fprintln(os.Stderr,line.String())
            }
            '''+key)
 f=O/'main.go';f.write_text(src,encoding='utf8')
 overlay=O/'overlay.json';overlay.write_text(json.dumps({'Replace':{str((root/'main.go').resolve()):str(f.resolve())}}))
 subprocess.run([str((L/'go/bin/go.exe').resolve()),'build','-overlay',str(overlay.resolve()),'-o','../transition.exe','.'],cwd=root,check=True)

def wave(k):
 out=O/f'{k}.txt'
 if out.exists():return
 raw=D/f'{k}.raw';dem=O/f'{k}.dem'
 try:
  with raw.open('rb') as f:op=bz2.open if f.read(3)==b'BZh' else zstandard.open
  with op(raw) as a,dem.open('wb') as b:shutil.copyfileobj(a,b)
  r=subprocess.run([L/'transition.exe',dem],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,GOMAXPROCS='2'),check=True)
  lines=[x for x in r.stderr.splitlines() if x.startswith((b'P ',b'A '))]
  assert len(lines)>500
  out.write_bytes(b'\n'.join(lines));print(k,len(lines))
 finally:dem.unlink(missing_ok=True)
if __name__=='__main__':
 build()
 with cf.ThreadPoolExecutor(6) as ex:list(ex.map(wave,[k for i,h,k in json.load(open('pilot/selection.json'))]))
