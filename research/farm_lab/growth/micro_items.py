from pathlib import Path
s=Path(__file__).with_name('extract20.py').read_text(encoding='utf-8-sig').replace("'bench20'","'benchItems'").replace("b'E ',b'H ',b'V ',b'Z '","b'H ',")
s=s.replace(' fmt.Printf("H %.4f %d %d %.0f', ' fmt.Printf("H %.4f %d %d %.0f')
i=s.index(' fmt.Printf("H ')
s=s[:i]+r'''
 _,_,_,_,_=hp,foe,ally,count,bf
 fmt.Printf("H %.4f %d",t,lvl)
 for j:=0;j<6;j++{fmt.Printf(" %s",s.slotItemName(h,j))}
 fmt.Println()'''+s[s.index('\n}',i):]
exec(s)
