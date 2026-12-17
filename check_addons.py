"""Validate included Lua snapshots without launching Dota or writing game files."""
from pathlib import Path
import sys
from lupa.lua51 import LuaRuntime

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base / "research/farm_lab/growth"))
from free_build import s

for name in ("farm_free", "farm_cal40", "farm_mirror122", "farm_replay17"):
    folder = base / "addons" / name
    if not (folder / "addoninfo.txt").is_file():
        raise FileNotFoundError(folder)
    vm = LuaRuntime()
    scripts = folder / "scripts/vscripts"
    source = (scripts / "addon_game_mode.lua").read_text(encoding="utf8")
    vm.execute(source)
    vm.compile((scripts / "farm_partner.lua").read_text(encoding="utf8"))
    if vm.globals().Activate is None:
        raise ValueError(name)
    if name == "farm_free" and source != s:
        raise ValueError("Rebuilt planner and bundled snapshot differ")
    print(name, "loaded")
