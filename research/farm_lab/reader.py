"""Compile an additive replay reader with a Go overlay. Do not edit the vendored parser."""
from pathlib import Path
import subprocess,json,os,gzip,sys,concurrent.futures
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SRC=ROOT/'local/src'
CACHE=ROOT/'local/farm_extract/v2'
CACHE.mkdir(exist_ok=True,parents=True)
def compile_reader(probe):
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=SRC).decode()
 src=src.replace('func main() {','var labSeen=map[string]bool{}\nfunc main() {')
 key='p.OnEntity(func(e *manta.Entity, op manta.EntityOp) error {'
 assert src.count(key)==1
 if probe:
  text=r"""
    if state.GameStartTime>0 && state.entityActual()>610 {
      cn:=e.GetClassName()
      if !labSeen[cn] && (strings.Contains(cn,"Courier") || cn=="CDOTA_DataDire" || cn=="CDOTA_BaseNPC_Creep_Lane" || cn=="CDOTA_BaseNPC_Creep_Neutral" || cn=="CDOTA_Unit_Hero_AntiMage" || strings.HasPrefix(cn,"CDOTA_Item_") || cn=="CDOTA_PlayerResource" || cn=="CDOTA_BaseNPC_Tower"){
        labSeen[cn]=true
        if !strings.HasPrefix(cn,"CDOTA_Item_") || !labSeen["sample_item"] {
            if strings.HasPrefix(cn,"CDOTA_Item_"){labSeen["sample_item"]=true}
            for field,v:=range e.Map(){fmt.Printf("%s %s %T %v\n",cn,field,v,v)}
        }
      }
      if state.entityActual()>619{os.Exit(0)}
    }
"""
 else:
  text='\nlabRead(state,e,op)\n'
  src+='\n'+(HERE/'reader.go.txt').read_text(encoding='utf-8-sig')
 src=src.replace(key,key+text)
 p=CACHE/'main.go';p.write_text(src,encoding='utf8')
 ov=CACHE/'overlay.json';ov.write_text(json.dumps({'Replace':{str(SRC/'main.go'):str(p)}}))
 exe=CACHE/('probe.exe' if probe else 'reader2.exe')
 subprocess.run([str(ROOT/'local/go/bin/go.exe'),'build','-overlay',str(ov),'-o',str(exe),'.'],cwd=SRC,check=True)
 return exe
if __name__=='__main__' and 'probe' in sys.argv:
 exe=compile_reader(True)
 with (CACHE/'probe.txt').open('wb') as fp:subprocess.run([exe,ROOT/'local/games/9143741984.raw'],stdout=fp,check=True)
if __name__=='__main__' and 'probe' not in sys.argv:
 import csv
 exe=compile_reader(False)
 def read(r):
  m=r['match']
  out=CACHE/(m+'.gz')
  if out.exists():return
  p=subprocess.run([exe,ROOT/f'local/games/{m}.raw'],env=dict(os.environ,LAB_SLOT=r['slot'],GOMAXPROCS="2"),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  if p.returncode or b'\nZ ' not in p.stdout or b'\nH ' not in p.stdout:
   print('ERROR',m,p.returncode,p.stderr[-350:],p.stdout[-180:],flush=True);return
  with gzip.open(out.with_suffix('.tmp'),'wb',compresslevel=2) as w:w.write(p.stdout)
  out.with_suffix('.tmp').replace(out)
  print(m,len(p.stdout),p.stdout.count(b'\nH '),p.stdout.count(b'\nC '),flush=True)
 rows=list(csv.DictReader((HERE/'coverage.csv').open(encoding='utf-8-sig')))
 rows.sort(key=lambda r:r['internal_hero']!='Anti-Mage')
 with concurrent.futures.ThreadPoolExecutor(4) as pool:
  list(pool.map(read,[r for r in rows if len(sys.argv)==1 or r['match'] in sys.argv]))

