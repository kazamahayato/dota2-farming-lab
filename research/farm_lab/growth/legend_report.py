from legend_cases import *
a=pd.read_csv(out/'legend335.csv').query('reason.isnull()').set_index(['match','t'])
b=pd.read_csv(out/'legend395.csv').set_index(['match','t']).loc[a.index]
assert b.reason.isna().all()
def pct(x,y):return f'{(x.sum()/y.sum()-1)*100:.1f}%'
def distance(seq):
 p=[(-5548,5469.7)]+[(cfg['X'][ord(i)-65],cfg['Y'][ord(i)-65]) for i in seq]
 return round(sum(math.dist(i,j) for i,j in zip(p,p[1:])))
s=f"""# 传奇敌法师路线对照

8 场各 40 秒。两条路线用同一模型估价，玩家顺序平均 {a.player.mean():.1f} 金，AI 平均 {a.model.mean():.1f} 金，合计提高 {pct(a.model,a.player)}。实际兵野收入均值 {a.real.mean():.1f} 金，玩家路线平均绝对估值误差 {(a.player-a.real).abs().mean():.1f} 金。误差与预测提升同量级，不能据此推算实战提升。

|比赛|开始|实际选点|AI 选点|玩家实收|玩家估值|AI 估值|估值差|固定玩家前两站后估值|
|---|---|---|---|---:|---:|---:|---:|---:|
"""
for (m,t),r in a.iterrows():
 s+=f'|{m}|{t//60}:{t%60:02}|{r.route}|{r.ai}|{r.real}|{r.player:.0f}|{r.model:.0f}|{r["diff"]:+.0f}|{r.two:.0f}|\n'
s+=f"""
只固定玩家第一站、其后 AI 规划，平均 {a['first'].mean():.1f} 金。固定前两站、其后 AI 规划，平均 {a.two.mean():.1f} 金。将步行速度从 335 改为 395，同八段重新规划后相对增益 {pct(b.model,b.player)}。保持原 AI 选点顺序并允许结束后续选，增益 {pct(b.frozen,b.player)}。这些是参数敏感性测试。

## 例子

9149463629 从 30:36 起，起点约 (-5548,5470)。玩家 CGJI，第一次打到野怪用了 10.1 秒，期间共闪烁 4 次。AI 规划 BDEFIH，预计闪烁 5 次。按起点和各营地中心直线相连分别约 {distance('CGJI')} 和 {distance('BDEFIH')} 地图单位，含闪烁位移，未计地形。可先练选择间距短、能连续收掉的营地，再看相同状态下实际收入和下一分钟的剩余资源。

线代表兵线，重复字母可表示刷新后重访。营地近似中心如下。

"""+'，'.join(f'{chr(65+i)} ({x},{y})' for i,(x,y) in enumerate(zip(cfg['X'][:11],cfg['Y'][:11])))+"""
 
## 筛选与局限

传奇标签按项目原分组。双方上路一塔已掉、狂战斧在身、存活且留在训练半区、无英雄交战记录、敌人距离至少 1500。按时间顺序切互不重叠的 40 秒段，11 场 21 段中 20 段生成计划，再排除队友进入 1500、疑似多批次叠野、资源匹配失败或模拟路线提前中断的片段。筛选会偏向容易模拟的路线。以伤害事件推断玩家访问顺序，按营地位置和兵线距离匹配，兵线波次存在歧义。

AI 只读取起点及此前录像，可见全图资源。双方使用相同攻击参数、闪烁调度、资源消失预测和金币估价。按等级四闪烁、6 秒冷却，不模拟蓝量耗尽。玩家访问顺序结束后如有余时允许 AI 补选。估值允许末站按比例计入。实收为兵线和野怪金币计数变化，可能包含幻象。AI 路径未在游戏内执行，也未检查改道后遭遇的敌人。搜索与评分共用模型，可能高估优势。40 秒结果无法代表连续多分钟收益。
"""
(out/'legend_report.md').write_text(s,encoding='utf8')
print(s[:1050])
