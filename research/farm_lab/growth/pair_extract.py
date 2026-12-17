from paired_scan import *
import subprocess,os,concurrent.futures as cf
out=base/'pairscan'
out.mkdir(exist_ok=True)
src=base/'src'
code=subprocess.check_output(['git','show','HEAD:main.go'],cwd=src).decode()
a='p.OnEntity(func(e *manta.Entity, op manta.EntityOp) error {'
code=code.replace(a,a+'\n labRead(state,e,op)\n')
a='logType := m.GetType()'
code=code.replace(a,a+r'''
 if actualTime>=580 && actualTime<=1203 {
 name:=state.LookupName(m.GetTargetName());atk:=state.LookupName(m.GetAttackerName())
 am:="npc_dota_hero_antimage"
 if logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_ABILITY && state.LookupName(m.GetInflictorName())=="antimage_blink" && atk==am {fmt.Printf("B %.4f\n",actualTime)}
 if logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DAMAGE{
 if (name==am && strings.HasPrefix(atk,"npc_dota_hero_") && name!=atk)||(atk==am && strings.HasPrefix(name,"npc_dota_hero_") && name!=atk){fmt.Printf("V %.4f\n",actualTime)}
 if atk==am && !m.GetIsAttackerIllusion() && (strings.HasPrefix(name,"npc_dota_neutral_")||strings.Contains(name,"creep_goodguys")||strings.Contains(name,"goodguys_siege")){
 h:=state.Parser.FindEntity(state.Players[labSlot].TPHeroEnt)
 if h!=nil{x,y:=micXY(h);fmt.Printf("K %.4f %s %.1f %.1f %d %d i%s\n",actualTime,name,x,y,m.GetValue(),m.GetHealth(),state.LookupName(m.GetInflictorName()))}
 }
 }
 }
''')
z=Path('../same_wave/probe.go.txt').read_text(encoding='utf-8-sig')
ext=Path('../reader.go.txt').read_text(encoding='utf-8-sig').replace('t>1380','t>1204')
ext=ext.replace(' c:=e.GetClassName()',r'''
 if t>580 && int(t*15)>prevPair {
 prevPair=int(t*15)
 hero:=s.Parser.FindEntity(s.Players[labSlot].TPHeroEnt)
 if hero!=nil && hero.GetClassName()=="CDOTA_Unit_Hero_AntiMage"{
 x,y:=micXY(hero);count:=0;foe,ally:=99999.,99999.
 for j:=0;j<10;j++{
 if j==labSlot{continue}
 a:=s.Parser.FindEntity(s.Players[j].TPHeroEnt)
 if a==nil{continue};count++
 hp,_:=a.GetInt32("m_iHealth");if hp<=0{continue}
 xx,yy:=micXY(a);d:=math.Hypot(x-xx,y-yy)
 if j/5==labSlot/5{ally=math.Min(ally,d)}else{foe=math.Min(foe,d)}
 }
 fmt.Printf("Q %.4f %.1f %.1f %.1f %.1f %d\n",t,x,y,foe,ally,count)
 }}
 c:=e.GetClassName()''')
code+='\nvar prevPair int\n'+ext+z[z.index('func micXY'):z.index('func micYaw')]
(out/'s.go').write_text(code,encoding='utf8')
(out/'overlay.json').write_text(json.dumps({'Replace':{str((src/'main.go').resolve()):str((out/'s.go').resolve())}}))
exe=(out/'pair.exe').resolve()
subprocess.run([(base/'go/bin/go.exe').resolve(),'build','-overlay',(out/'overlay.json').resolve(),'-o',exe,'.'],cwd=src,check=True)
def run(a):
 m,r,b,t,raw,slot=a
 path=out/m
 if path.exists():return
 with path.with_suffix('.tmp').open('wb') as f:
  subprocess.run([exe,raw],env=dict(os.environ,LAB_SLOT=str(slot),GOMAXPROCS='2'),stdout=f,check=True)
 path.with_suffix('.tmp').replace(path)
 print(m,flush=True)
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(run,sorted([a for a in games() if a[2] and max(a[3])<=1170],key=lambda a:max(a[3]))))
