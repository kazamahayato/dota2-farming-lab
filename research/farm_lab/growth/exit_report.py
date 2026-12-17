from pathlib import Path
import pandas as pd
o=Path(__file__).resolve().parent/'oracle'
d=pd.read_csv(o/'exit_runs.csv')
b=pd.read_csv(o/'finish_fixed.csv')
assert d.run.is_unique and (d.total==d.lane+d.neutral).all()
assert (d.early_lh<=d.lh).all() and (d.early_wild<=d.wild).all()
assert (d.win<=d.segments).all() and (d['first']+d.second_only<=d.plans).all()
n=d.segments.sum()
def avg(col):return (col*d.segments).sum()/n
print(d.to_string(index=False))
report=f"""# 敌法师清野结束位置预测

{len(d)} 场本地 10 到 20 分钟测试。farm_exit 以同一决策时刻的候选资源、参数与冷却分别运行两次 60 秒规划，只执行新预测下的第一步。旧版从第一只野怪的位置继续规划。新版从当前野怪平均位置沿来路回退至多 110 码，近似英雄的攻击站位。该假设用于已知野怪，未来刷新仍按营地坐标。奖励仍为击杀金币。没有跨场更新权重。

- {n} 次有目标野怪击杀的决策中，新预测有 {d.win.sum()} 次更靠近实测位置。两种平均误差约为 {avg(d.old):.0f} 和 {avg(d.new):.0f} 码，相对减少 {1-avg(d.new)/avg(d.old):.1%}。
- 规划起点到末次击杀的预计耗时平均绝对误差 {avg(d.time_error):.2f} 秒，含赶路。预计剩余闪烁冷却平均绝对误差 {avg(d.cd_error):.2f} 秒。按冷却不足 0.1 秒判为就绪，有 {d.wrong.sum()} 次与实测不一致。没有比较蓝量。
- {d.plans.sum()} 次规划中首站不同 {d['first'].sum()} 次，首站相同且第二站不同 {d.second_only.sum()} 次。后续会重新规划。
- 新版平均收入 {d.total.mean():.1f}，相比旧版五场均值 {b.total.mean():.1f} 变化 {d.total.mean()/b.total.mean()-1:+.1%}。旧版未在同一随机条件下独立执行，不能归因。前四分钟平均兵线与野区收入分别为 {d.early_l.mean():.1f} 和 {d.early_n.mean():.1f}。

控制台人工转录，个别末位可能有误，均值按每局显示值加权。收尾定义为这次决策内最后一个目标野怪死亡时的英雄位置，部分清营也计入，不含没有击杀的尝试。误差只代表新版走过的路线。运行 exit_test.py 可复核模拟场景，exit_report.py 重算汇总。"""
(o/'exit_report.md').write_text(report,encoding='utf8')
print(report)
