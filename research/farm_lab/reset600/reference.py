"""Read the first wave after 10:00 as a validation target only."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from restore import restore

def reference(match_id=9143741984):
    before = restore(match_id, 600)["units"]
    after = restore(match_id, 601.5)["units"]
    old = {r["handle"] for r in before}
    return Counter((r["name"].rsplit("_", 1)[-1], r["maxhp"])
                   for r in after if r["kind"] in ("L","S") and r["handle"] not in old)

if __name__ == "__main__":
    print(reference())
