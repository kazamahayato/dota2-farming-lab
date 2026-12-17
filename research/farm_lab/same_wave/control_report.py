import pandas as pd
from pathlib import Path
z=pd.read_csv('control.csv')
assert len(z)==18 and z.groupby(['match','start']).size().eq(3).all()
def count(x):return int(x.sum())
s=f"""# 敌法师录像指令复现实验

## 结论

原录像 6 波均为 4 个正补。每波固定指令重放 3 次，原清线时间内共获得 {count(z.lh)}/72 个正补，{count(z.dead==4)}/18 次清完，{count(z.lh==4)}/18 次拿满。放宽 0.5 秒，{count(z.clear<=z.human_sec+.5)}/18 次清完。继续观察到兵线清完或 28 秒，最终共 {count(z.end_lh)}/72 个正补。

首击绝对误差中位数约 {z.first_abs.median():.2f} 秒，首个敌兵死亡误差中位数约 {z.death_abs.median():.2f} 秒。录像结束时刻英雄位置偏差中位数约 {z.offset.median():.0f} 个地图单位。初始动作接近无法保证后续补刀窗口一致。

|比赛|起始秒|原耗时秒|按时正补（3 次）|按时死亡数（3 次）|最终正补（3 次）|结束位置偏差均值|
|---|---:|---:|---|---|---|---:|
"""
def seq(v):return '、'.join(map(str,v.astype(int)))
for (m,t),v in z.groupby(['match','start']):
 s+=f'|{m}|{t:.1f}|{v.human_sec.iloc[0]:.2f}|{seq(v.lh)}|{seq(v.dead)}|{seq(v.end_lh)}|{v.offset.mean():.0f}|\n'
s+="""
## 方法与限制

使用原 5 场比赛的 6 个场景。继承上一轮的装备、英雄、小兵、经验冻结和白昼设置。按录像旁观者指令记录的顺序、相对时间和目标下令。开场前最后一条移动或攻击指令在开场后首个逻辑帧重发。目标已死亡则跳过，保留同帧多次下令。无法保证引擎接受了每条指令。每轮检查英雄等级、敏捷、平均攻击、装备槽、生成坐标和兵血。

以录像第 4 个敌兵死亡为截止时刻，到时读取正补和死亡数并发出停止指令。继续观察后续变化，可能有自动攻击。最终正补只作敏感性检查。原 AI 试验采用生成后 0.1 秒开始决策，且会持续根据血量选目标。这里重放固定指令，不作自适应修正。两个试验的正补数不能拿来比较人机强弱。

控制台手工转录，时间和坐标按约数理解。control.csv 中 lh、dead、offset 分别为截止时正补、死亡数、位置差，end_lh 为观察结束时正补，skips 为目标失效跳过的指令数。不能区分误差来自仇恨、碰撞、随机伤害、动作进度、指令记录还是执行时间。建议做同一环境内的策略对照，先对齐逐次命中与目标血量，再用录像衡量速度差距。
"""
Path('control.md').write_text(s,encoding='utf8')
print(s[:700])
