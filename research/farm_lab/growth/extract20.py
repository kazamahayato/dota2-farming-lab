from pathlib import Path
import subprocess,os,csv,json,sys,concurrent.futures as cf
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]/'local';SRC=BASE/'src'
OUT=BASE/'bench20';OUT.mkdir(exist_ok=True)
def build():
 src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=SRC).decode()
 k='p.OnEntity(func(e *manta.Entity, op manta.EntityOp) error {'
 src=src.replace(k,k+'\n labRead(state,e,op)\n')
 k='logType := m.GetType()'
 src=src.replace(k,k+r'''
 if actualTime>=590 && actualTime<=1205 && logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DAMAGE{
 name:=state.LookupName(m.GetTargetName());atk:=state.LookupName(m.GetAttackerName())
 if (name=="npc_dota_hero_antimage" && !m.GetIsTargetIllusion() && strings.HasPrefix(atk,"npc_dota_hero_") && name!=atk) || (atk=="npc_dota_hero_antimage" && !m.GetIsAttackerIllusion() && strings.HasPrefix(name,"npc_dota_hero_") && atk!=name){
 fmt.Printf("V %.4f\n",actualTime)
 }
 }
 ''')
 ext=(HERE.parent/'reader.go.txt').read_text(encoding='utf-8-sig').split(' kind:=""')[0].replace('t>1380','t>1204').replace('t < -15','t < 575').replace(' f:=func(k string)float32',' _=func(k string)float32')
 ext+=r'''
 frame:=int(t*5)
 if frame<=prev20{return};prev20=frame
 h:=s.Parser.FindEntity(s.Players[labSlot].TPHeroEnt)
 if h==nil||h.GetClassName()!="CDOTA_Unit_Hero_AntiMage"{return}
 hp,_:=h.GetInt32("m_iHealth");lvl,_:=h.GetInt32("m_iCurrentLevel")
 x,y:=micXY(h)
 foe,ally:=99999.,99999.
 count:=0
 for j:=0;j<10;j++{
 if j==labSlot{continue}
 a:=s.Parser.FindEntity(s.Players[j].TPHeroEnt)
 if a==nil{continue};count++
 health,_:=a.GetInt32("m_iHealth")
 if health<=0{continue}
 xx,yy:=micXY(a);d:=math.Hypot(x-xx,y-yy)
 if j/5==labSlot/5{ally=math.Min(ally,d)}else{foe=math.Min(foe,d)}
 }
 bf:=0
 for j:=0;j<6;j++{if s.slotItemName(h,j)=="item_bfury"{bf=1;break}}
 fmt.Printf("H %.4f %d %.0f %.0f %d %d %d\n",t,hp,foe,ally,count,bf,lvl)
}
var prev20 int
'''
 z=(HERE.parent/'same_wave/probe.go.txt').read_text(encoding='utf-8-sig')
 src+='\n'+ext+z[z.index('func micXY'):z.index('func micYaw')]
 code=OUT/'b.go';code.write_text(src,encoding='utf8')
 ov=OUT/'overlay.json';ov.write_text(json.dumps({'Replace':{str(SRC/'main.go'):str(code)}}))
 subprocess.run([BASE/'go/bin/go.exe','build','-overlay',ov,'-o',OUT/'bench.exe','.'],cwd=SRC,check=True)
def extract(m):
 dest=OUT/(m+'.txt')
 if dest.exists():return
 raw=next(p/(m+'.raw') for p in [BASE/'games',BASE/'opp',BASE/'route_bc/extra'] if (p/(m+'.raw')).exists())
 r=subprocess.run([OUT/'bench.exe',raw],env=dict(os.environ,LAB_SLOT=slots[m],GOMAXPROCS='2'),capture_output=True,timeout=160,check=True)
 lines=[l for l in r.stdout.splitlines() if l[:2] in [b'E ',b'H ',b'V ',b'Z ']]
 dest.write_bytes(b'\n'.join(lines))
 print(m,len(lines),lines[-1][:40],flush=True)
if __name__=='__main__':
 build()
 slots={r['match']:r['slot'] for path in [HERE.parent/'opponent/matches.csv',BASE/'route_bc/extra.csv'] for r in csv.DictReader(open(path,encoding='utf-8-sig'))}
 games=[r['match'] for r in csv.DictReader(open(HERE.parent/'route_bc/splits.csv',encoding='utf-8-sig')) if r['rank']=='冠绝']
 with cf.ThreadPoolExecutor(5) as ex:
  for m,f in [(m,ex.submit(extract,m)) for m in games]:
   if f.exception():print("ERR",m,repr(f.exception()),flush=True)
