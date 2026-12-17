from pathlib import Path
import sys,subprocess,json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from reader import ROOT,SRC,CACHE
src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=SRC).decode()
key='p.OnEntity(func(e *manta.Entity, op manta.EntityOp) error {'
src=src.replace(key,key+r"""
 if state.GameStartTime>0 && state.entityActual()>600 {
  h:=state.Parser.FindEntity(state.Players[6].TPHeroEnt)
  if h==nil{panic("no hero")}
  fmt.Println(h.GetClassName(),state.entityActual())
  for _,kind:=range []string{"m_hItems","m_hAbilities"}{
   for i:=0;i<=17;i++{
    v,ok:=h.GetUint32(fmt.Sprintf("%s.%04d",kind,i))
    if !ok||v>=16777215||v==0{continue}
    a:=state.Parser.FindEntity(int32(v&0x3fff));if a==nil{continue}
    cd,_:=a.GetFloat32("m_fCooldown");n,_:=a.GetInt32("m_iCurrentCharges")
    fmt.Println(i,a.GetClassName(),v,"cd",cd,"ch",n)
    if strings.Contains(a.GetClassName(),"Treads") || i==15{
     for k,v:=range a.Map(){if strings.Contains(k,"Stat") || strings.Contains(k,"Charge") || strings.Contains(k,"Cost") || strings.Contains(k,"Purchas"){fmt.Println(k,v)}}
    }
   }
  }
  os.Exit(0)
 }
""")
p=CACHE/'r600.go';p.write_text(src,encoding='utf8')
ov=CACHE/'r600.json';ov.write_text(json.dumps({'Replace':{str(SRC/'main.go'):str(p)}}))
exe=CACHE/'r600.exe'
subprocess.run([str(ROOT/'local/go/bin/go.exe'),'build','-overlay',str(ov),'-o',str(exe),'.'],cwd=SRC,check=True)
subprocess.run([exe,ROOT/'local/games/9143741984.raw'],check=True)
