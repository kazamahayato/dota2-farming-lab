from pathlib import Path
import subprocess
root=Path('local/src')
f=root/'main.go'
src=subprocess.check_output(['git','show','HEAD:main.go'],cwd=root).decode()
key='state.Players[playerIdx].Gold += gold'
assert src.count(key)==1
src=src.replace(key,key+'''
                if state.GameStartTime > 0 {
                    fmt.Fprintf(os.Stderr,"G,%.3f,%d,%d,%d\\n",actualTime,playerIdx,goldReason,gold)
                }''')
f.write_text(src,encoding='utf8')
subprocess.run([str(Path('local/go/bin/go.exe').resolve()),'build','-o','../gold.exe','.'],cwd=root,check=True)

