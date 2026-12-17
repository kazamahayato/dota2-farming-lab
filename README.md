# Dota 2 Farming Lab

[中文研究说明](README.zh-CN.md) · [Run a local experiment](RUN.md) · [Contribute](CONTRIBUTING.md)

**What does an Immortal carry do with the seconds between two waves?** We trace last hits, movement, damage and gold from Dota 2 replays, then give an Anti-Mage controller a similar starting state in a local custom game. The aim is to separate route choice, execution and resource availability.

> Early research prototype. The live controller uses search and scripted actions. Replay prediction is a separate experiment. No matchmaking, full-game strategy or general rank estimate.

## Where the time goes

We found 952 lane → jungle → lane cycles in 45 matches across five groups. A cycle starts at the final lane last hit before a run of neutral kills and ends at the next lane last hit. In the two groups below, each hero has three matches per rank.

| Median time between lane last hits | Immortal | Legend |
|---|---:|---:|
| Anti-Mage | 27.53 s | 43.83 s |
| Kez | 45.98 s | 60.00 s |
| Monkey King | 31.93 s | 48.47 s |
| Pooled | **33.50 s** (197 cycles) | **49.03 s** (167 cycles) |

The pooled sample includes interruptions, deaths and illusion income. Cycles from the same match are correlated. These are descriptive medians. [Cycle data](research/pilot/cycles/clean.csv) · [By hero](research/pilot/cycles/by_hero.csv)

**A closer look changes the question.** In a separate 71-segment analysis without recorded combat or death, we stopped the clock at the next hit on a lane creep. Median time to first neutral damage was **5.23 s vs 9.07 s**. In 27 segments with similar lane conditions, both groups returned in about 33 s. Immortal players collected gold in at least two camps in 11/14 cases, Legend players in 5/13. Yet across the 22 segments lasting 23–43 s, median neutral gold was **92 vs 94**. Visiting more camps alone does not guarantee more gold. [Subgroups](research/pilot/route33/compare.csv) · [Explore the routes locally](RUN.md)

![Two Anti-Mage routes over three minutes, with movement and gold](research/farm_lab/growth/oracle/long_routes.png)

In this three-minute pair, the Immortal player walked about 35,797 units and blinked 17 times. The Legend player walked 45,049 units and blinked 13 times. The gold gap shrank from **122 to 30** when both windows shifted by 24 seconds. Starting positions, items and lane resources differed. [Full comparison](research/farm_lab/growth/oracle/long_report.md)

## What the AI can do

- **Plan** several camps and lane waves ahead, compare walking with Blink, estimate clear times and resource expiry, and reconsider a camp mid-clear.
- **Act** in a local Dota 2 match, choose cleave targets and last-hit creeps. In 60 paired camp trials, five-hit search reduced mean first-to-last-hit time from **5.71 to 5.18 s**. [Trials](research/farm_lab/growth/oracle/focus_summary.csv)
- **Predict** future positions in a separate supervised experiment. On 39 held-out games, the selected model was within 800 units at 5 s in 61.4% of samples, falling to 36.0% at 10 s. [Metrics](research/farm_lab/route_bc/metrics.csv)

### Same replay start, different outcomes

Only lane and neutral gold counts. Each row compares one recorded player to one local run. These are different matches, equipment states and resource schedules.

| Replay | Window | Legend | AI | Difference |
|---|---|---:|---:|---:|
| [9143647651](research/farm_lab/growth/oracle/replay17.md) | 17:40–18:20, matched respawn groups | 513 | 357 | −30.4% |
| [9149658284](research/farm_lab/growth/oracle/mirror122_report.md) | 28:56–30:58, retest | 1,578 | 1,790 | +13.4% |

The longer run gained 164 of its 212 extra gold from lane creeps. That is also the least certain part of the reconstruction. Distant waves follow recorded positions and health caps until the hero approaches. Other heroes, exact vision, illusions, stacking, random rolls and skill builds are incompletely modeled. The AI can inspect resources outside player vision but stays inside a training boundary. **These two cases cannot establish that the AI beats Legend players.**

## Try it

Run `python verify.py` with Python 3.10+ from a clone. No game or packages are needed to check the published tables. For local Dota experiments see [RUN.md](RUN.md). The [research archive](research/) includes historical scripts that depend on external replays and caches. Raw replays, account records and model checkpoints are excluded.

## Help us test the next hypothesis

Can we reproduce the difference by forcing both routes through the same controller? Can a fog-limited agent spot the next wave in time? Can a second hero use the same planner with a different attack and mobility model? See [small experiments to start with](CONTRIBUTING.md) or [open an issue](https://github.com/kazamahayato/dota2-farming-lab/issues).

Data sources include [OpenDota](https://www.opendota.com/) and Valve match replays. See the [replay parser](https://github.com/Resolut1onEDL/dota-replay-parser). Independent research project, unaffiliated with Valve.
