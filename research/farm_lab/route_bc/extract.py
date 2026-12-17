"""Read raw match orders, world updates and Anti-Mage state in one parser pass."""
from pathlib import Path
import sys,subprocess,os,io,concurrent.futures as cf,csv,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from reader import ROOT,HERE,SRC
from storage import cols
import polars as pl
OUT=ROOT/'local'/'route_bc';OUT.mkdir(exist_ok=True)
def build():
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=SRC).decode()
 ent='p.OnEntity(func(e *manta.Entity, op manta.EntityOp) error {'
 callback='p.Callbacks.OnCDOTAUserMsg_SpectatorPlayerUnitOrders(func(m *dota.CDOTAUserMsg_SpectatorPlayerUnitOrders) error {'
 assert src.count(ent)==src.count(callback)==1
 src=src.replace(ent,ent+'\nlabRead(state,e,op)\n')
 src=src.replace(callback,callback+r'''
    if state.GameStartTime>0 && state.entityActual()>=460 {
     for _,unit:=range m.GetUnits(){
      if unit==0 || unit!=state.Players[labSlot].TPHeroEnt {continue}
      h:=state.Parser.FindEntity(unit)
      if h==nil || h.GetClassName()!="CDOTA_Unit_Hero_AntiMage"{continue}
      x,y:=float32(-9999),float32(-9999)
      if xy:=m.GetPosition();xy!=nil{x,y=xy.GetX(),xy.GetY()}
      class:=func(id int32)string{
       if id<=0{return "-"};v:=state.Parser.FindEntity(id);if v==nil{return "-"};return v.GetClassName()
      }
      fmt.Printf("O %d %.4f %d %.3f %.3f %d %s %s %t %d\n",state.CurrentTick,state.entityActual(),m.GetOrderType(),x,y,m.GetTargetIndex(),class(m.GetTargetIndex()),class(m.GetAbilityId()),m.GetQueue(),len(m.GetUnits()))
      break
     }
    }
 ''')
 ext=(HERE/'reader.go.txt').read_text(encoding='utf-8-sig').replace('if t>1380','if t>930')
 ext=ext.replace('frame:=int(math.Floor(t*5))','rate:=2.0;if kind=="H"{rate=5};frame:=int(math.Floor(t*rate))')
 src+='\n'+ext
 code=OUT/'reader.go';code.write_text(src,encoding='utf8')
 ov=OUT/'overlay.json';ov.write_text(json.dumps({'Replace':{str(SRC/'main.go'):str(code)}}))
 subprocess.run([ROOT/'local/go/bin/go.exe','build','-overlay',ov,'-o',OUT/'route.exe','.'],cwd=SRC,check=True)
def extract(row):
 m=row['match'];dest=OUT/m
 if (dest/'done').exists():return
 raw=ROOT/'local'/('games' if int(row['original']) else 'opp')/(m+'.raw')
 if not raw.exists():raw=OUT/'extra'/(m+'.raw')
 r=subprocess.run([OUT/'route.exe',raw],env=dict(os.environ,LAB_SLOT=row['slot'],GOMAXPROCS='2'),capture_output=True,check=True,timeout=135)
 assert b'\nZ ' in r.stdout,(m,r.stdout[-80:])
 columns={**cols,'O':'order wx wy target class ability queued controlled'}
 data={k:io.BytesIO() for k in columns}
 for line in r.stdout.splitlines():
  k=chr(line[0])
  if k in data:data[k].write(line[2:]+b'\n')
 dest.mkdir(exist_ok=True)
 sizes={}
 for k,buf in data.items():
  buf.seek(0)
  names=('tick t '+columns[k]).split()
  df=pl.read_csv(buf,separator=' ',has_header=False,new_columns=names,null_values=['-9999'],infer_schema_length=None)
  assert len(df.columns)==len(names)
  if k in ('H','P','E','C'):df=df.filter(pl.col('t')>=450)
  df.write_parquet(dest/(k+'.parquet'))
  sizes[k]=len(df)
 assert sizes['O']>0
 (dest/'done').write_text(json.dumps(sizes))
 print('done',m,sizes['O'],sizes['H'],flush=True)
def rows():
 r=[a for a in csv.DictReader(open(HERE/'opponent/matches.csv',encoding='utf-8-sig')) if int(a['role'])==1]
 if (OUT/'extra.csv').exists():r+=list(csv.DictReader(open(OUT/'extra.csv',encoding='utf-8-sig')))
 return r
if __name__=='__main__':
 build()
 work=rows()
 if len(sys.argv)>1:work=[r for r in work if r['match'] in sys.argv]
 with cf.ThreadPoolExecutor(4) as ex:
  for f in cf.as_completed([ex.submit(extract,r) for r in work]):
   if f.exception():print('ERR',repr(f.exception()),flush=True)

