# Running the experiments / 运行实验

## 1. Verify the numbers / 复算表格

Clone or download the repository, then run from its root with Python 3.10+.

```sh
python -X utf8 verify.py
```

Expected output includes 197 Immortal and 167 Legend cycles, matched camp times of 15.07 and 15.97 seconds, and 1,790 gold in the 122-second AI retest. The script checks exported observations, not their extraction from raw replay packets. 从仓库根目录运行，无需游戏或第三方包。实机结算数值由控制台人工转录。

Open [兵野路线.html](research/pilot/route33/兵野路线.html) locally in a browser after downloading. GitHub shows source for HTML. The map uses grid coordinates, while the Anti-Mage reports use world units, approximately (grid − 128) × 128 per axis. 下载后双击 HTML 可筛选和回看片段。不要直接混用两套坐标。

## 2. Local Dota 2 only / 本地自定义对局

Requires a Dota 2 installation capable of loading local add-ons and access to the developer console. Tested on Windows. Use an idle client, outside any live match. Copy one folder from [addons](addons) into the game's `game/dota_addons/` directory. Keep its folder name and avoid overwriting existing work. For example, check for `game/dota_addons/farm_mirror122/addoninfo.txt`. Use the matching line in the **Dota 2 console**.

需要可加载本地插件的 Dota 2 和开发者控制台。仅用于本地研究。把对应文件夹整体复制到游戏的 `game/dota_addons/` 下，在游戏控制台中选择执行一行。脚本会控制英雄、调整本地游戏倍速并自动结算。请勿在匹配或排位时运行。

| Command | Experiment | Look for |
|---|---|---|
| `dota_launch_custom_game farm_mirror122 dota` | 28:56–30:58, two replay-derived waves of camp respawns and approximate lane playback | SNAP, HERO, GO, SPLIT, END122 |
| `dota_launch_custom_game farm_replay17 dota` | 17:40–18:20 jungle, conditional respawn replacement | RESTORE, REPLAY |
| `dota_launch_custom_game farm_free dota` | 10:00–20:00 local dual-agent training scenario | CASH, FREE, DUO DONE |
| `dota_launch_custom_game farm_cal40 dota` | Same training setup, 40 s forecasts | CAL, C40, DUO DONE |

Wait for the accelerated clock to reach the test window. For mirror122, expect 32 neutrals, 23,185 total HP, zero mismatches, level 21 and 166 agility at the simulated TP landing. Check that G equals L + N. L and N are gold, LH and W are counts. SPLIT gives cumulative income at 30 s intervals. The script stops issuing orders and restores speed at the end, while the map stays open. If interrupted, leave the local match and check game speed. Game updates, random rolls and entity order may change outcomes. Please report errors with the patch, scenario and relevant lines only.

首选 mirror122。到达录像传送落点后，核对初始 32 只野怪，总血量 23,185，bad 为 0，英雄 21 级、敏捷 166。END122 中 G 应等于兵线金 L 加野怪金 N。SPLIT 每 30 秒记录累计金币。测试结束后地图保持打开。若中途停止请退出本地对局并检查倍速。请勿提交含账号、服务器或网络信息的整份控制台日志。

## 3. Develop the planner / 修改规划器

The installed snapshots under addons are self-contained. To check the free planner and rebuild into the ignored build directory, use a fresh Python 3.12 environment at the repository root.

```sh
python -m pip install lupa==2.8
python check_addons.py
cd research/farm_lab/growth
python focus_unit.py
python free_build.py
```

The build starts from [finish_base.lua](research/farm_lab/growth/finish_base.lua). The exit, tempo and free builders apply ordered edits. See [camp_focus.lua](research/farm_lab/growth/camp_focus.lua) for cleave scoring and [mirror122.lua](research/farm_lab/growth/mirror122.lua) for creep playback. Run the build manually, then copy the desired output from build to a separate local installation. The two replay scenarios are frozen snapshots. Regenerating them requires original local caches.

研究目录是实验历史。部分旧脚本在导入时就会下载、生成或写入本地插件，有些保留原 Steam 路径。仅按上面的入口运行。重新解析需要自备录像、解析工具、OpenDota 元数据和衍生缓存。完整复训环境与模型权重未随仓库分发。历史脚本中的相对路径以各自实验目录为准。

Historical scripts in research may download files, write to legacy Steam paths or run on import. Review them individually. Full replay extraction and model training need additional dependencies, private caches and potentially expired replay downloads. This release supports table verification, offline Lua checks and local add-on runs without those caches.
