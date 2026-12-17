from pathlib import Path
exec(Path(__file__).with_name("spawn_check.py").read_text(encoding='utf-8-sig').split('exec(s)')[0])
s=s.replace("benchBatch","benchSwing").replace("b'W ',","b'W ',b'K ',").replace(" and r['match'] in wanted","")
i=s.index(' if (name==')
s=s[:i]+r'''
 if atk=="npc_dota_hero_antimage" && !m.GetIsAttackerIllusion() && strings.HasPrefix(name,"npc_dota_neutral_"){
 h:=state.Parser.FindEntity(state.Players[labSlot].TPHeroEnt)
 if h!=nil{
 x,y:=micXY(h)
 fmt.Printf("K %.4f %s %.1f %.1f %d %d i%s n%s e%s\n",actualTime,name[17:],x,y,m.GetValue(),m.GetHealth(),state.LookupName(m.GetInflictorName()),state.slotItemName(h,15),state.slotItemName(h,17))
 }
 }'''+s[s.index("\n }\n '''",i):]
exec(s)
