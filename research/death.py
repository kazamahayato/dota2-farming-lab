from units import *
O=L/'deaths';O.mkdir(exist_ok=True)
def build2():
 root=L/'src'
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=root).decode()
 key='delete(s.LaneCreeps, idx)'
 assert src.count(key)==1
 src=src.replace(key,'''if c:=s.LaneCreeps[idx]; c!=nil {
            cx,_:=e.GetUint64("CBodyComponent.m_cellX")
            cy,_:=e.GetUint64("CBodyComponent.m_cellY")
            xy:=cellFine(e,cx,cy)
            fmt.Fprintf(os.Stderr,"D %.4f %d %t %.4f %.4f %d %t\\n",s.entityActual(),c.lane,c.radiant,xy[0],xy[1],idx,e.GetClassName()=="CDOTA_BaseNPC_Creep_Siege")
        }
        '''+key)
 key='state.Players[atkIdx].LaneCreepKills++'
 src=src.replace(key,key+'''
                            fmt.Fprintf(os.Stderr,"K %.4f %d %s %.4f %.4f\\n",actualTime,atkIdx,targetName,m.GetLocationX(),m.GetLocationY())''')
 key='state.observeBuilding(e)'
 assert key in src
 src=src.replace(key,key+'''
            if e.GetClassName()=="CDOTA_BaseNPC_Tower" && op&manta.EntityOpCreated!=0 {
                cx,_:=e.GetUint64("CBodyComponent.m_cellX")
                cy,_:=e.GetUint64("CBodyComponent.m_cellY")
                xy:=cellFine(e,cx,cy)
                fmt.Fprintf(os.Stderr,"T %d %d %.4f %.4f\\n",cx,cy,xy[0],xy[1])
            }''')
 f=O/'main.go';f.write_text(src,encoding='utf8')
 overlay=O/'overlay.json';overlay.write_text(json.dumps({'Replace':{str((root/'main.go').resolve()):str(f.resolve())}}))
 subprocess.run([str((L/'go/bin/go.exe').resolve()),'build','-overlay',str(overlay.resolve()),'-o','../death.exe','.'],cwd=root,check=True)
def death(k):
 out=O/f'{k}.txt'
 if out.exists():return
 raw=D/f'{k}.raw';dem=O/f'{k}.dem'
 try:
  with raw.open('rb') as f:op=bz2.open if f.read(3)==b'BZh' else zstandard.open
  with op(raw) as a,dem.open('wb') as b:shutil.copyfileobj(a,b)
  r=subprocess.run([L/'death.exe',dem],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,GOMAXPROCS='2'),check=True)
  lines=[x for x in r.stderr.splitlines() if x.startswith((b'D ',b'K ',b'T '))]
  assert len(lines)>500
  out.write_bytes(b'\n'.join(lines));print(k,len(lines))
 finally:dem.unlink(missing_ok=True)
if __name__=='__main__':
 build2()
 with cf.ThreadPoolExecutor(6) as ex:list(ex.map(death,[k for i,h,k in json.load(open('pilot/selection.json'))]))
