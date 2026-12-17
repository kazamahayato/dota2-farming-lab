from pathlib import Path
s=Path('extract20.py').read_text(encoding='utf-8-sig').replace("'bench20'","'benchLegs'").replace("b'E ',b'H ',b'V ',b'Z '","b'B ',")
s=s.replace(' if actualTime>=590',r'''
 if actualTime>=590 && actualTime<=1201 && logType==dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_ABILITY && state.LookupName(m.GetInflictorName())=="antimage_blink" && state.LookupName(m.GetAttackerName())=="npc_dota_hero_antimage"{
 fmt.Printf("B %.4f\n",actualTime)
 }
 if actualTime>=590''')
s=s.replace(' games=[',' wanted={r["match"] for r in csv.DictReader(open(HERE/"oracle/compare_control.csv")) if r["ok"]=="True"}\n games=[').replace("if r['rank']=='冠绝'","if r['rank']=='冠绝' and r['match'] in wanted")
exec(s)
