from pathlib import Path
import sys
sys.path.insert(0,"local/lib")
import zstandard, shutil, subprocess
from parse import parse
import urllib.request
if not Path("local/od.json").exists():
    urllib.request.urlretrieve("https://api.opendota.com/api/matches/9143833635","local/od.json")
p=Path("local/game.bz2")
if not p.exists() or p.stat().st_size < 55920779:
    subprocess.run(["curl.exe","-fsSL","--retry","3","-C","-","http://replay445.valve.net/570/9143833635_1261240408.dem.bz2","-o",p],check=True)
if p.stat().st_size != 55920779:
    raise ValueError("Unexpected sample size")
with zstandard.open(p) as src, open("local/game.dem","wb") as dst:
    shutil.copyfileobj(src,dst)
parse(Path("local/game.dem"))


