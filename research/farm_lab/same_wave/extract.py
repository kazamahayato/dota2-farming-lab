"""Parser overlay for frame-level unit health, hero orientation and combat evidence."""
from pathlib import Path
import subprocess,os,csv,json,sys,io,concurrent.futures as cf,polars as pl
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];BASE=ROOT/'local';SRC=BASE/'src'
OUT=BASE/'same_wave';OUT.mkdir(exist_ok=True)
def rows():
 return list(csv.DictReader(open(HERE.parent/'route_bc/splits.csv',encoding='utf-8-sig')))
def build():
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=SRC).decode()
 k='state.CurrentTick = p.NetTick'
 key='p.OnEntity(func(e *manta.Entity, op manta.EntityOp) error {'
 assert src.count(key)==1
 src=src.replace(key,key+'\n microObserve(state,e,op)\n')
 key='logType := m.GetType()'
 assert src.count(key)==1
 src=src.replace(key,key+r'''
 if actualTime>=570 && actualTime<=906 && logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DAMAGE{
  name:=state.LookupName(m.GetTargetName())
  atk:=state.LookupName(m.GetAttackerName())
  if (isLaneCreepName(name)||isNeutralCreepName(name)) && atk=="npc_dota_hero_antimage" && !m.GetIsAttackerIllusion(){
   inf:=state.LookupName(m.GetInflictorName())
   if inf==""{inf="-"}
   fmt.Printf("A %.4f %s %d %d %s\n",actualTime,name,m.GetValue(),m.GetHealth(),inf)
  }
 }
 ''')
 src+='\n'+(HERE/'probe.go.txt').read_text(encoding='utf-8-sig')
 code=OUT/'micro.go';code.write_text(src,encoding='utf8')
 ov=OUT/'overlay.json';ov.write_text(json.dumps({'Replace':{str(SRC/'main.go'):str(code)}}))
 subprocess.run([BASE/'go/bin/go.exe','build','-overlay',ov,'-o',OUT/'micro.exe','.'],cwd=SRC,check=True)
def extract(m):
 dest=OUT/m
 if (dest/'done').exists():return
 raw=next(p/(m+'.raw') for p in [BASE/'games',BASE/'opp',BASE/'route_bc/extra'] if (p/(m+'.raw')).exists())
 slot=slots[m]
 p=subprocess.run([OUT/'micro.exe',raw],env=dict(os.environ,LAB_SLOT=slot,GOMAXPROCS='2'),capture_output=True,check=True,timeout=150)
 assert p.stdout.endswith(b'END\n'),p.stdout[-80:]
 cols={'P':'f slot x y','H':'f t x y yaw lo hi bonus bat agi age hp','U':'f id handle kind x y hp mx armor age reach name yaw lo hi','A':'t name dmg left inf'}
 data={k:io.BytesIO() for k in cols}
 for l in p.stdout.splitlines():
  if chr(l[0]) in data:data[chr(l[0])].write(l[2:]+b'\n')
 dest.mkdir(exist_ok=True)
 sizes=[]
 for k,buf in data.items():
  buf.seek(0);d=pl.read_csv(buf,separator=' ',has_header=False,new_columns=cols[k].split(),infer_schema_length=None)
  assert len(d.columns)==len(cols[k].split())
  if k=='U':d=d.sort(['handle','f'])
  if k=='A':d=d.sort('t')
  d.write_parquet(dest/(k+'.parquet'))
  sizes.append(len(d))
 (dest/'done').write_text(str(sizes))
 print(m,sizes,flush=True)
if __name__=='__main__':
 build()
 slots={r['match']:r['slot'] for path in [HERE.parent/'opponent/matches.csv',BASE/'route_bc/extra.csv'] for r in csv.DictReader(open(path,encoding='utf-8-sig'))}
 games=sys.argv[1:] or [r['match'] for r in rows() if r['rank'] in ('冠绝','职业')]
 with cf.ThreadPoolExecutor(4) as ex:
  for m,f in [(m,ex.submit(extract,m)) for m in games]:
   if f.exception():print("ERR",m,repr(f.exception()),flush=True)

