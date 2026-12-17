from pathlib import Path
import hashlib
import pandas as pd
o=Path(__file__).resolve().parent/'oracle'
lua=Path('D:/steam/steamapps/common/dota 2 beta/game/dota_addons/farm_finish/scripts/vscripts/addon_game_mode.lua')
digest='12BE513A8386F2D76ABBCE98D9FBBC6B53F7A69EC0E1D9E104112C0B405AAA7C'
assert hashlib.sha256(lua.read_bytes()).hexdigest().upper()==digest
a=pd.read_csv(o/'finish_fixed.csv')
assert list(a.run)==list(range(1,len(a)+1))
assert (a.total==a.lane+a.neutral).all()
assert ((a.bf>600)&(a.bf<1200)).all()
a['hud_delta']=a.hud-a.lh-a.wild
assert (a.turn<=a.repeat).all()
print(a.to_string(index=False))
print(a.describe().T.round(2))
if len(a)==5:
    g=a.total
    note=f"""# 敌法师固定策略复测

本次连续 {len(a)} 场，10 至 20 分钟，仅统计兵线与野怪击杀金。先前 5359 金的探索局单独保留，不计入复测。未固定随机种子，各场重新启动，无跨局参数更新。局内自适应照常运行。

- 平均 {g.mean():.1f} 金，中位数 {g.median():.0f} 金，范围 {g.min()} 至 {g.max()}。样本标准差 {g.std():.1f} 金，占均值 {g.std()/g.mean():.1%}。
- 达到 5359 金的有 {(g>=5359).sum()} 场，均值较探索局变化 {g.mean()/5359-1:+.1%}。
- 平均小兵 {a.lh.mean():.1f} 个，收入 {a.lane.mean():.1f} 金。平均野怪 {a.wild.mean():.1f} 个，收入 {a.neutral.mean():.1f} 金。
- 共 {a.breaks.sum()} 次等刀干预，{a.timeouts.sum()} 次目标无进展超时，{a.fix.sum()} 次移动恢复尝试。最长无击杀间隔 {a.gap.max():.1f} 秒。
- 第三场首次启动停在选队界面，重启后完成。数据从游戏控制台人工转录，秒数与触发次数为截图读数，个别末位可能有误，结束时控制台的分类计数为准，稍后界面正补与分类合计差值依次为 {a.hud_delta.fillna("未读清").tolist()}，未把差额归入两类。bf 为狂战斧时间，单位为游戏秒。gap 为各局最大击杀间隔，含首尾。breaks 记录主动出刀决策，不能直接当作多补到的小兵。repeat、turn、clip 分别记录重复触边、提前绕行和越界纠正。
- 固定脚本 farm_finish 的 SHA256 为 {digest}。仅用于观察该版本波动，未做同种子配对对照。
"""
    (o/'finish_fixed.md').write_text(note,encoding='utf8')
    print(note)


