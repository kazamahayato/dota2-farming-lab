"""Windows x64. Run from this directory."""
import hashlib, subprocess, sys, json, urllib.request
from pathlib import Path

root = Path("local")
root.mkdir(exist_ok=True)
exe = root/"parser.exe"
version = "4.20.1"
digest = "acf0ed353eb9ac4cc497e1f373a3a17870ac3d7eb3b01c90c3441ab4d6d9fb27"

def parse(path):
    if not exe.exists():
        urllib.request.urlretrieve(f"https://github.com/Resolut1onEDL/dota-replay-parser/releases/download/v{version}/parser-win-x64.exe", exe)
    if hashlib.sha256(exe.read_bytes()).hexdigest() != digest:
        raise ValueError("Parser SHA-256 mismatch")
    with path.open("rb") as f:
        if f.read(8) != b"PBDEMS2\0":
            raise ValueError("Expected uncompressed Source 2 replay")
    out = root/(path.stem+".json")
    tmp = out.with_suffix(".part")
    with tmp.open("wb") as f:
        subprocess.run([exe,path],stdout=f,check=True)
    data = json.loads(tmp.read_bytes())
    if len(data["players"]) != 10:
        raise ValueError("Expected 10 players")
    tmp.replace(out)
    print(out)

if __name__ == "__main__":
    parse(Path(sys.argv[1]))
