"""Compile the existing lane-HP reader with gold and unit death columns via Go overlay."""
from pathlib import Path
import json,subprocess,os,sys,time,gzip,concurrent.futures as cf,bz2,zstandard,shutil,csv
base=Path(__file__).resolve().parents[2]
L=base/"local"; pool=L/"opp"
def build():
 if not (L/"lanehp/main.go").exists():
  sys.path.insert(0,str(base))
  import hp_extract
  hp_extract.build()
 src=(L/"lanehp/main.go").read_text(encoding="utf-8-sig")
 def add(key,new):
  nonlocal src
  assert src.count(key)==1
  src=src.replace(key,new)
 k='state.Players[playerIdx].Gold += gold'
 add(k,k+r'''
              if state.GameStartTime>0 && actualTime>=465 && actualTime<=1040{
                fmt.Fprintf(os.Stderr,"G %.4f %d %d %d\n",actualTime,playerIdx,goldReason,gold)
              }''')
 k='delete(s.LaneCreeps, idx)'
 add(k,r'''if c:=s.LaneCreeps[idx]; c!=nil{
    fmt.Fprintf(os.Stderr,"D %.4f %d %t %.3f %.3f %d\n",s.entityActual(),c.lane,c.radiant,c.hx,c.hy,idx)
   }
   '''+k)
 f=pool/'track.go';f.write_text(src,encoding="utf8")
 ov=pool/'go-overlay.json';ov.write_text(json.dumps({'Replace':{str(L/'src/main.go'):str(f)}}))
 subprocess.run([L/"go/bin/go.exe","build","-overlay",ov,"-o",pool/"wave.exe","."],cwd=L/"src",check=True)
def parse(raw):
 k=raw.stem
 done=pool/(k+".state")
 if done.exists():return
 dem=pool/f"{k}.dem"
 try:
  with raw.open("rb") as f: op=bz2.open if f.read(3)==b'BZh' else zstandard.open
  with op(raw) as fi,dem.open('wb') as fo:
   assert fi.read(8)==b'PBDEMS2\0'
   fo.write(b'PBDEMS2\0');shutil.copyfileobj(fi,fo)
  p=subprocess.run([pool/"wave.exe",dem],capture_output=True,check=True,timeout=180,env=dict(os.environ,GOMAXPROCS="2"))
  d=json.loads(p.stdout)
  assert str(d['id'])==k and len(d['players'])==10 and len(d['positionTrack'])>985, (d['id'],len(d['players']),len(d['positionTrack']))
  out={a:d[a] for a in ['id','durationSeconds','positionTrack','damageSeconds','buildingKills','towers','parserVersion']}
  out["players"]=[{a:v[a] for a in ['heroId','heroName','position','lane','isRadiant']} for v in d["players"]]
  logs=[s for s in p.stderr.splitlines() if s[:2] in (b'P ',b'D ',b'A ',b'U ',b'G ') and 465<=float(s.split(b' ',2)[1])<=1030]
  assert len(logs)>1000 and any(s.startswith(b'G ') for s in logs),len(logs)
  with gzip.open(pool/(k+".gz"),'wb',compresslevel=1) as f:f.write(b'\n'.join(logs))
  done.write_bytes(json.dumps(out,separators=(',',':')).encode())
  print("parsed",k,len(logs),[v['position'] for v in out['players'] if v['heroId']==1],flush=True)
 except Exception as e:print("error",k,str(e)[:140],flush=True)
 finally:dem.unlink(missing_ok=True)
def run():
 build()
 init=[L/'games'/(r["match"]+'.raw') for r in csv.DictReader(open(base/"farm_lab/coverage.csv",encoding="utf-8-sig")) if r["internal_hero"]=='Anti-Mage']
 seen=set()
 with cf.ThreadPoolExecutor(4) as ex:
  while True:
   for f in init+sorted(pool.glob("*.raw")):
    if f.stem not in seen:seen.add(f.stem);ex.submit(parse,f)
   if "follow" not in sys.argv or (pool/"finished").exists():break
   time.sleep(2)
if __name__=="__main__":run()

