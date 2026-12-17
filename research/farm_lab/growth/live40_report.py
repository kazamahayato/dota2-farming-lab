from live40_score import *
import numpy as np
r=pd.read_csv(out/'live40_summary.csv')
def info(x):
 return f'|{int(x.run)}|{int(x.total)}|{int(x.lane)}|{int(x.neutral)}|{int(x.n)}|{x.to_hit:.2f}|{x.clear:.2f}|{x.mae:.2f}|{x.bias:+.2f}|'
lines=['# 本地双 AI 实机校准','','Dota 2 自定义地图 farm_cal40，10–20 分钟。双方上路一塔移除，保留训练半区、对手、正常蓝量与自动购装。将规划时长由 60 秒改为 40 秒。结算后恢复原倍速。控制台数值人工抄录。','','|局|兵野总金|兵线|野怪|狂战后可计时营地|出发到首击秒|首击到末杀秒|总耗时平均绝对误差秒|预测减实际秒|','|---|---|---|---|---|---|---|---|---|']
for x in r.itertuples():
 assert x.total==x.lane+x.neutral
 lines.append(info(x))
lines+=['','计时排除中途离营和缺首击或击杀记录的目标。出发到首击包含移动与攻击前摇。','','## 40 秒预测','', '拿到狂战斧后的首个可规划时点开始，上一段结束后在下个规划点取样。记录搜索预期兵野金币与实际到账，窗口互不重叠。执行期间可重规划。','', '|局|段数|平均预测|平均实收|原始平均绝对误差|校准后平均绝对误差|','|---|---|---|---|---|---|']
for i,g in d.groupby('run'):
 lines.append(f'|{i}|{len(g)}|{g.pred.mean():.1f}|{g.actual.mean():.1f}|{g.err.mean():.1f}|{g.new_err.mean():.1f}|')
lines+=['',f'第一局实收合计除以预测合计得到 {k:.4f}。第二局固定此系数，平均绝对误差变化 {test.new_err.mean()-test.err.mean():+.1f} 金。只对离线预测金额试算，未修改训练版的选点和奖励。','', '没有复刻传奇录像的逐帧状态。这里的比较只能评估本地 AI 的预测，不可直接乘到传奇对照百分比上。']
(out/'live40_report.md').write_text('\n'.join(lines),encoding='utf8')
print('\n'.join(lines))
