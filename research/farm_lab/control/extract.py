"""Extract local action alternatives at the instant of a replay order."""
import subprocess,json,sys,os,csv,concurrent.futures,io
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from reader import CACHE,SRC,ROOT,HERE
def build():
    s=subprocess.check_output(['git','show','HEAD:main.go'],cwd=SRC).decode()
    key="func main() {"
    s=s.replace(key,key+"""
    var slot int
    fmt.Sscanf(os.Getenv("LAB_SLOT"),"%d",&slot)
    creeps:=map[int32]*manta.Entity{}
    """)
    key='p.OnEntity(func(e *manta.Entity, op manta.EntityOp) error {'
    s=s.replace(key,key+"""
    switch e.GetClassName(){
    case "CDOTA_BaseNPC_Creep_Lane","CDOTA_BaseNPC_Creep_Siege","CDOTA_BaseNPC_Creep_Neutral":
       if op&manta.EntityOpDeleted!=0 {delete(creeps,e.GetIndex())} else {creeps[e.GetIndex()]=e}
    }
    """)
    key='p.Callbacks.OnCDOTAUserMsg_SpectatorPlayerUnitOrders(func(m *dota.CDOTAUserMsg_SpectatorPlayerUnitOrders) error {'
    s=s.replace(key,key+r"""
    if state.GameStartTime>0 && state.entityActual()>1200{fmt.Println("END");os.Exit(0)}
    hero:=state.Players[slot].TPHeroEnt
    for _,u:=range m.GetUnits(){
      if hero==0 || u<=0{continue}
      h:=state.Parser.FindEntity(hero);if h==nil||h.GetClassName()!="CDOTA_Unit_Hero_AntiMage"{continue}
      o:=m.GetOrderType()
      if u!=hero{
        c:=state.Parser.FindEntity(u);if c==nil||c.GetClassName()!="CDOTA_Unit_Courier"{continue}
        id,ok:=c.GetUint32("m_nPlayerOwnerID");pid,yes:=h.GetUint32("m_iPlayerID")
        if !ok || !yes || id!=pid{continue}
        a:=state.Parser.FindEntity(m.GetAbilityId());if a!=nil{fmt.Printf("C,%d,%d,%s\n",state.CurrentTick,o,a.GetClassName())}
        continue
      }
      if m.GetQueue() || !(o==4||o==1||o==10||o==33||o==3||o==5){continue}
      if o==5 {a:=state.Parser.FindEntity(m.GetAbilityId());if a==nil||a.GetClassName()!="CDOTA_Ability_AntiMage_Blink"{continue}}
      loc:=func(e *manta.Entity)[2]float64{
         x,_:=e.GetUint64("CBodyComponent.m_cellX");y,_:=e.GetUint64("CBodyComponent.m_cellY")
         p:=cellFine(e,x,y);return [2]float64{float64(p[0]),float64(p[1])}
      }
      xy:=loc(h)
      side,_:=h.GetUint64("m_iTeamNum")
      for id,c:=range creeps{
        if waiting,_:=c.GetBool("m_bIsWaitingToSpawn");waiting{continue}
        hp,_:=c.GetInt32("m_iHealth");if hp<=0{continue}
        pos:=loc(c);dist:=128*math.Hypot(pos[0]-xy[0],pos[1]-xy[1]);if dist>950{continue}
        mx,_:=c.GetInt32("m_iMaxHealth");if mx<=0{continue}
        team,_:=c.GetUint64("m_iTeamNum")
        k:=1;if team==side{k=2}else if c.GetClassName()=="CDOTA_BaseNPC_Creep_Neutral"{k=3}
        fmt.Printf("T,%d,%d,%d,%d,%d,%.2f,%d,%d\n",state.CurrentTick,o,m.GetTargetIndex(),id,k,dist,hp,mx)
      }
      break
    }
""")
    path=CACHE/'control.go';path.write_text(s,encoding='utf8')
    ov=CACHE/'control.json';ov.write_text(json.dumps({'Replace':{str(SRC/'main.go'):str(path)}}))
    exe=CACHE/'control.exe'
    subprocess.run([str(ROOT/'local/go/bin/go.exe'),'build','-overlay',str(ov),'-o',str(exe),'.'],cwd=SRC,check=True)
    return exe
def run(r):
    m=r['match'];f=CACHE/m/'choices.parquet'
    if f.exists():return
    raw=subprocess.check_output([exe,ROOT/f'local/games/{m}.raw'],env=dict(os.environ,GOMAXPROCS="2",LAB_SLOT=r['slot']),stderr=subprocess.PIPE)
    assert raw.endswith(b'END\n')
    d=pd.read_csv(io.BytesIO(raw[:-4]),names='type tick order target id kind distance hp mx'.split(),dtype={'target':str})
    d.to_parquet(f,index=False)
    print(m,len(d),d.type.value_counts().to_dict(),flush=True)
if __name__=='__main__':
    exe=build()
    rows=[r for r in csv.DictReader((HERE/'manifest.csv').open(encoding='utf-8-sig')) if r['hero']=='敌法师']
    with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(run,rows))
