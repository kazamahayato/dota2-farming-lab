"""Extract original orders with same-frame state, including player movement out of fountain."""
import sys, os, subprocess, json, csv, concurrent.futures, io
from pathlib import Path
import pandas as pd
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent))
from reader import SRC,ROOT,HERE,CACHE
def build():
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=SRC).decode()
 key='p.Callbacks.OnCDOTAUserMsg_SpectatorPlayerUnitOrders(func(m *dota.CDOTAUserMsg_SpectatorPlayerUnitOrders) error {'
 assert src.count(key)==1
 src=src.replace(key, 'var slotProbe int\nfmt.Sscanf(os.Getenv("LAB_SLOT"),"%d",&slotProbe)\n'+key+r"""
     if state.GameStartTime>0 && state.entityActual()>=1201 {
       fmt.Printf("END %.6f\n",state.GameStartTime-state.EntityAxisOffset)
       os.Exit(0)
     }
     for _,unit:=range m.GetUnits(){
      if unit==0 || unit!=state.Players[slotProbe].TPHeroEnt{continue}
      h:=state.Parser.FindEntity(int32(unit))
      if h==nil || h.GetClassName()!="CDOTA_Unit_Hero_AntiMage"{continue}
      cx,_:=h.GetUint64("CBodyComponent.m_cellX");cy,_:=h.GetUint64("CBodyComponent.m_cellY")
      xy:=cellFine(h,cx,cy)
      hp,_:=h.GetInt32("m_iHealth");mana,_:=h.GetFloat32("m_flMana")
      x,y:="","";if pos:=m.GetPosition();pos!=nil{x=fmt.Sprint(pos.GetX());y=fmt.Sprint(pos.GetY())}
      class:=func(id int32)string{
        if id<=0{return ""}
        a:=state.Parser.FindEntity(id)
        if a==nil{return ""}
        return a.GetClassName()
      }
      fmt.Printf("%d,%.4f,%d,%.6f,%.6f,%d,%.2f,%d,%s,%s,%d,%s,%d,%s,%t,%d\n",state.CurrentTick,state.GameTime(),unit,xy[0],xy[1],hp,mana,m.GetOrderType(),x,y,m.GetTargetIndex(),class(m.GetTargetIndex()),m.GetAbilityId(),class(m.GetAbilityId()),m.GetQueue(),len(m.GetUnits()))
      break
     }
""")
 path=CACHE/'orders_live.go';path.write_text(src,encoding='utf8')
 overlay=CACHE/'live_overlay.json';overlay.write_text(json.dumps({'Replace':{str(SRC/'main.go'):str(path)}}))
 exe=CACHE/'live_orders.exe'
 subprocess.run([str(ROOT/'local/go/bin/go.exe'),'build','-overlay',str(overlay),'-o',str(exe),'.'],cwd=SRC,check=True)
 return exe
def run(row):
 m=row['match']
 dest=CACHE/m/'orders_live.parquet'
 if dest.exists():return
 out=subprocess.check_output([exe,ROOT/f'local/games/{m}.raw'],stderr=subprocess.PIPE,env=dict(os.environ,GOMAXPROCS='2',LAB_SLOT=row['slot']))
 data,epoch=out.split(b'END ')
 df=pd.read_csv(io.BytesIO(data),names='tick t hero_idx grid_x grid_y hp mana order x_world y_world target target_class ability ability_class queued controlled'.split())
 df['t']-=float(epoch)
 df.insert(0,'match',int(m))
 df['side']=int(row['slot'])//5
 df['fold']=int(row['fold'])
 df.to_parquet(dest,index=False)
 print(m,len(df),round(df.t.min(),1),len(df[df.t<0]),flush=True)
if __name__=='__main__':
 exe=build()
 rows=[r for r in csv.DictReader((HERE/'manifest.csv').open(encoding='utf-8-sig')) if r['hero']=='敌法师']
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(run,rows))
