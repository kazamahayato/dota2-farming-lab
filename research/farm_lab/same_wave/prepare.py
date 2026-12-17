from pathlib import Path
p=Path('../micro_bc')
s=(p/'extract_micro.py').read_text(encoding='utf-8-sig').replace("BASE/'micro_bc'","BASE/'same_wave'").replace('for r in rows()]',"for r in rows() if r['rank'] in ('冠绝','职业')]").replace("cols={'H'","cols={'P':'f slot x y','H'").replace("reach name yaw","reach name yaw lo hi")
Path('extract.py').write_text(s)
s=(p/'probe.go.txt').read_text(encoding='utf-8-sig').replace('>1500','>3100').replace(' for _,u:=range microUnits{',r'''
 for i:=0;i<10;i++{
 if i==microSlot{continue}
 a:=s.Parser.FindEntity(s.Players[i].TPHeroEnt)
 if a==nil{continue}
 hp,_:=a.GetInt32("m_iHealth")
 if hp>0{xx,yy:=micXY(a);fmt.Printf("P %d %d %.1f %.1f\n",frame,i,xx,yy)}
 }
 for _,u:=range microUnits{''').replace('  fmt.Printf("U',r'''  nm,_:=s.Parser.LookupStringByIndex("UnitNames",name);if nm==""{nm="unknown"}
  dl,_:=u.GetInt32("m_iDamageMin");dh,_:=u.GetInt32("m_iDamageMax")
  fmt.Printf("U''').replace(r'%d %d %.1f\n",frame,u',r'%d %s %.1f %d %d\n",frame,u').replace('ra,name,micYaw(u)','ra,nm,micYaw(u),dl,dh')
Path('probe.go.txt').write_text(s)

