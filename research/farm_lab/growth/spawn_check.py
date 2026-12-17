from pathlib import Path
s=Path(__file__).with_name('extract20.py').read_text(encoding='utf-8-sig').replace("'bench20'","'benchBatch'")
go=r'''
 for j,d:=range campKills(s) {
 l:=s.SpawnLives[j];if l.summoned||l.woke<=0{continue}
 p:=s.CampSpawners[l.camp]
 fmt.Printf("W %.4f %d %.3f %.0f %.0f %.4f %.4f %d %s\n",d.t,d.owner,l.woke,p[0],p[1],l.killed,l.died,d.gold,l.species)
 }
 os.Exit(0)'''
s=s.replace(' code=OUT', ' assert '+repr('fmt.Println("Z",s.CurrentTick,t);os.Exit(0)')+' in src\n src=src.replace('+repr('fmt.Println("Z",s.CurrentTick,t);os.Exit(0)')+','+repr(go)+')\n code=OUT').replace("b'E ',b'H ',b'V ',b'Z '","b'W ',").replace(' games=[',' wanted={r["match"] for r in csv.DictReader(open(HERE/"audit_minutes.csv")) if int(r["t"])>=840}\n games=[').replace("if r['rank']=='冠绝'","if r['rank']=='冠绝' and r['match'] in wanted")
exec(s)

