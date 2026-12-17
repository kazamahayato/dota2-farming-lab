from pathlib import Path
s=Path(__file__).with_name('extract20.py').read_text(encoding='utf-8-sig').replace("'bench20'","'benchAudit'")
s=s[:s.index(' if actualTime>=590')]+r'''
 if actualTime>=590 && actualTime<=1205 && (logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DAMAGE || logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DEATH){
 name:=state.LookupName(m.GetTargetName());atk:=state.LookupName(m.GetAttackerName())
 if atk=="npc_dota_hero_antimage" && strings.HasPrefix(name,"npc_dota_neutral_"){
 h:=state.Parser.FindEntity(state.Players[labSlot].TPHeroEnt)
 if h!=nil {x,y:=micXY(h);fmt.Printf("K %.4f %s %t %t %.1f %.1f %d\n",actualTime,name,m.GetIsAttackerIllusion(),logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DEATH,x,y,m.GetValue())}
 }
 }
 '''+s[s.index("''')",s.index(' if actualTime>=590')):]
s=s.replace("b'E ',b'H ',b'V '","b'K '").replace("if r['rank']=='冠绝'","if r['rank']=='冠绝' and r['match'] in wanted").replace(' games=[',' wanted={r["match"] for r in csv.DictReader(open(HERE/"kills20.csv")) if r["quiet"]=="True" and float(r["share"])==1}\n games=[')
exec(s)
