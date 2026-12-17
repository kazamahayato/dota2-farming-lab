from pathlib import Path
import subprocess,json
root=Path('local/src')
f=root/'main.go'
s=f.read_text(encoding='utf8')
key='tiers := campTiers(state)'
s=s.replace(key,key+'''
    for j,pt := range state.CampSpawners {
        fmt.Fprintf(os.Stderr,"C,%.0f,%.0f,%s\\n",pt[0],pt[1],tiers[j])
    }''',1)
f.write_text(s,encoding='utf8')
subprocess.run([str(Path('local/go/bin/go.exe').resolve()),'build','-o','../map.exe','.'],cwd=root,check=True)
r=subprocess.run(['local/map.exe','local/game.dem'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,check=True)
Path('camps.csv').write_bytes(b'x,y,tier\n'+b''.join(x[2:]+b'\n' for x in r.stderr.splitlines() if x.startswith(b'C,')))
