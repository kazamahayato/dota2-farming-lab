"""Check published observations. Python 3.10+ with no third-party dependencies."""
import csv
from pathlib import Path
from statistics import median, mean

root = Path(__file__).resolve().parent / "research"
oracle = root / "farm_lab/growth/oracle"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(value, expected, tol=0.00011):
    if abs(value - expected) > tol:
        raise ValueError(f"Got {value}, expected {expected}")


cycles = read(root / "pilot/cycles/clean.csv")
segments = read(root / "pilot/route33/segments.csv")
check(len(cycles), 952)
check(len({x["match"] for x in cycles}), 45)
for rank, label in [("冠绝", "Immortal"), ("传奇", "Legend")]:
    subset = [x for x in cycles if x["group"] == rank]
    for ref in read(root / "pilot/cycles/by_hero.csv") + read(root / "pilot/cycles/groups.csv"):
        if ref["group"] != rank:
            continue
        rows = [x for x in subset if "hero" not in ref or x["hero"] == ref["hero"]]
        check(len(rows), int(ref["n"]))
        check(median(float(x["gap"]) for x in rows), float(ref["gap"]))
    print(label, "cycles", len(subset), "median gap", round(median(float(x["gap"]) for x in subset), 2))
    for ref in read(root / "pilot/route33/compare.csv"):
        if ref["group"] != rank:
            continue
        rows = [x for x in segments if x["group"] == rank]
        sample = ref["sample"]
        if sample.startswith("上轮"):
            rows = [x for x in rows if int(x["op"]) and (sample=="上轮" or int(x["same"]))]
        elif sample.startswith("23"):
            rows = [x for x in rows if 23 <= float(x["duration"]) <= 43]
        check(len(rows), int(ref["n"]))
        check(len({x["match"] for x in rows}), int(ref["games"]))
        for k, field in [("duration","total"), ("a","hit"), ("d","return_time"), ("cash","gold")]:
            check(median(float(x[k]) for x in rows), float(ref[field]))
        check(sum(float(x["camps"]) >= 2 for x in rows), int(ref["multi"]))
        print(" ", sample, len(rows), "first hit", ref["hit"], "gold", ref["gold"])
    for file, expected in [("long_results", (2301,2179)), ("long_shift", (2170,2140))]:
        rows = [x for x in read(oracle / (file+".csv")) if x["rank"] == rank]
        check(sum(float(x["lane"]) + float(x["wild"]) for x in rows if x["minute"]!="all"),
              expected[rank=="传奇"])
    window = next(x for x in read(oracle/"paired_windows.csv") if x["scope"]=="matched" and x["rank"]==rank)
    check(float(window["neutral"]),203)
    print("  matched camps", window["seconds"], "s")
focus = read(oracle/"focus_first.csv")+read(oracle/"focus_mid.csv")
check(len(focus),60)
for key in ("old_s","new_s"):
    print(key, round(mean(float(x[key]) for x in focus),2))
for x in read(oracle/"mirror122.csv"):
    total = int(x["lane"])+int(x["neutral"])
    print(x["trial"], total, "gold", round(total*60/int(x["seconds"]),1), "farm GPM")
print("OK. These checks verify exported tables, not the running game.")
