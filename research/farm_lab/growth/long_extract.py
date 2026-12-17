from pathlib import Path
s=Path('pair_extract.py').read_text(encoding='utf-8-sig').replace("'pairscan'","'longscan'").replace('1203','1923').replace('1204','1924')
s=s.replace('if (name==am','if !m.GetIsAttackerIllusion() && !m.GetIsTargetIllusion() && ((name==am').replace('name!=atk){fmt.Printf','name!=atk)){fmt.Printf')
s=s.replace(' c:=e.GetClassName()\'\'\')',''' c:=e.GetClassName()
 if os.Getenv("LIGHT")=="1" && c!="CDOTA_Unit_Hero_AntiMage" && c!="CDOTA_DataDire" && c!="CDOTA_DataRadiant" && c!="CDOTA_BaseNPC_Tower"{return}
\'\'\')''')
s=s[:s.index('with cf.ThreadPoolExecutor')].replace('path=out/m','path=out/(m+(".lite" if light else ".full"))').replace("GOMAXPROCS='2'","GOMAXPROCS='2',LIGHT=str(int(light))")
s=s.replace(' if atk==am && !m.GetIsAttackerIllusion()',r'''
 if (strings.HasPrefix(name,"npc_dota_neutral_")||strings.Contains(name,"creep_goodguys")||strings.Contains(name,"goodguys_siege")) && strings.HasPrefix(atk,"npc_dota_hero_"){
 h:=state.Parser.FindEntity(state.Players[labSlot].TPHeroEnt)
 if h!=nil {x,y:=micXY(h);fmt.Printf("A %.4f %s %s %t %d %d %.1f %.1f\n",actualTime,name,atk,m.GetIsAttackerIllusion(),m.GetValue(),m.GetHealth(),x,y)}
 }
 if atk==am && !m.GetIsAttackerIllusion()''')
exec(s)
import sys
light=len(sys.argv)==1
matches={a[0]:a for a in games() if a[2] and max(a[3])<=1720}
for a in d[(d.side==1)&d['rank'].isin(['传奇','冠绝'])].itertuples():
 m=str(a.match)
 raw=base/'route_bc/extra'/(m+'.raw')
 if raw.exists():matches[m]=(m,a.rank,1,[0,0],raw,slots[a.match])
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(run,sorted([a for a in matches.values() if light or a[0] in sys.argv],key=lambda a:(a[1]!='传奇',max(a[3])))))
