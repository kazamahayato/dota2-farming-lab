"""Probe typed replay orders for two target carries. Does not connect to the game."""
from reader import SRC,ROOT,HERE,CACHE
import subprocess,json,os,csv,concurrent.futures
import pandas as pd
def build():
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=SRC).decode()
 key='p.Callbacks.OnCDOTAUserMsg_SpectatorPlayerUnitOrders(func(m *dota.CDOTAUserMsg_SpectatorPlayerUnitOrders) error {'
 assert src.count(key)==1
 src=src.replace(key, key+r"""
    if state.GameStartTime > 0 {
     q:=state.entityActual()
     if q>1201 {fmt.Println("END");os.Exit(0)}
     if q>=600 && q<1200 && len(m.GetUnits())>0 {
      var slot int
      fmt.Sscanf(os.Getenv("LAB_SLOT"),"%d",&slot)
      for _,unit:=range m.GetUnits() {
       if unit!=state.Players[slot].TPHeroEnt || unit==0 {continue}
       pos:=m.GetPosition()
       x,y:="",""
       if pos!=nil { x=fmt.Sprint(pos.GetX());y=fmt.Sprint(pos.GetY()) }
       class:=func(id int32)string{
        if id<=0{return ""}
        a:=state.Parser.FindEntity(id)
        if a==nil{return ""}
        return a.GetClassName()
       }
       fmt.Printf("%d,%.4f,%d,%d,%s,%s,%d,%s,%d,%s,%t,%d\n",state.CurrentTick,q,unit,m.GetOrderType(),x,y,m.GetTargetIndex(),class(m.GetTargetIndex()),m.GetAbilityId(),class(m.GetAbilityId()),m.GetQueue(),len(m.GetUnits()))
       break
      }
     }
    }
""")
 path=CACHE/'order_main.go';path.write_text(src,encoding='utf8')
 overlay=CACHE/'order_overlay.json';overlay.write_text(json.dumps({'Replace':{str(SRC/'main.go'):str(path)}}))
 exe=CACHE/'order_probe.exe'
 subprocess.run([str(ROOT/'local/go/bin/go.exe'),'build','-overlay',str(overlay),'-o',str(exe),'.'],cwd=SRC,check=True)
 return exe
def run(row):
 m=row['match']
 out=subprocess.check_output([exe,ROOT/f'local/games/{m}.raw'],env=dict(os.environ,GOMAXPROCS='2',LAB_SLOT=row['slot']))
 assert out.endswith(b'END\n')
 from io import BytesIO
 df=pd.read_csv(BytesIO(out[:-4]),names='tick t hero_idx order x_world y_world target target_class ability ability_class queued controlled'.split())
 df.insert(0,'match',int(m))
 return df
if __name__=='__main__':
 exe=build()
 rows=[r for r in csv.DictReader((HERE/'coverage.csv').open(encoding='utf-8-sig')) if r['match'] in ('9143741984','9143742535')]
 with concurrent.futures.ThreadPoolExecutor(2) as pool:d=pd.concat(list(pool.map(run,rows)))
 d.to_csv(HERE/'order_sample.csv',encoding='utf-8-sig',index=False)
 print(d.groupby(['match','order']).size().unstack().fillna(0).to_string())
 print(d[d.order==5].groupby(['match','ability_class'],dropna=False).size().head(8))
 print(d[d.order==4].target_class.value_counts().head())
 print(d[d.order==5].head(3).to_string(index=False))
