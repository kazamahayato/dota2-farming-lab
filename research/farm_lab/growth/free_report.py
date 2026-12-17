from pathlib import Path
import csv,statistics
root=Path(__file__).resolve().parent/'oracle'
def read(file):
    with (root/file).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
old=[r for r in read('tempo_runs.csv') if r['mode']=='live']
runs=read('free_runs.csv')
def avg(rows,k):return statistics.mean(int(r[k]) for r in rows)
def total(k):return sum(int(r[k]) for r in runs)
lines=['# 敌法师中途接线与闪烁测试','','本地双 AI，10–20 分钟。对手、半区、装备、拉野逻辑不变。每局从同一组参数开始，局内更新估值。两项改动同时启用。记录来自游戏控制台人工转录。','',
'野怪受到英雄伤害后，下一次常规扫描若仍有同组活怪且己方半区有可接小兵，则重新规划，比较继续当前营地和立刻接线。保留 60 秒搜索和终点估值。拉野动作执行期间沿用原逻辑。未清完即改道的样本跳过整营用时与单怪均值更新。','',
'常规路线比较步行和闪烁，不设置最短距离。考虑冷却、施法耗时、技能射程和半区边界。常规闪烁以发令后 1.5 秒内观察到冷却跃升确认。短目标按发令时目标距离不超过 820 码计算，区别于落点距离。','',
'|场次|总金|兵线金|野怪金|正补|野怪数|复评|离营|接线有收入|接线金|常规闪烁|短目标|',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for r in runs:
    assert int(r['total'])==int(r['lane'])+int(r['neutral'])
    assert int(r['checks'])>=int(r['leave'])>=int(r['paid'])
    assert int(r['casts'])>=int(r['short'])>=int(r['near'])
    lines.append('|'+ '|'.join(r[k] for k in 'run total lane neutral lh wild checks leave paid coins casts near'.split())+'|')
lines.append('')
for k,name in zip(['total','lane','neutral','lh','wild'],['总金','兵线金','野怪金','正补','野怪数']):
    a,b=avg(old,k),avg(runs,k)
    lines.append(f'- {name} 从旧版 {len(old)} 场平均 {a:.1f} 到新版 {len(runs)} 场平均 {b:.1f}，变化 {b-a:+.1f}（{b/a-1:+.1%}）。')
lines+=['',f"共复评 {total('checks')} 次，离营 {total('leave')} 次，有收入 {total('paid')} 次。当次接线期间共获得 {total('coins')} 兵线金。常规闪烁 {total('casts')} 次，其中目标在 820 码以内 {total('near')} 次，指令落点在 820 码以内 {total('short')} 次。越界纠正 {total('clip')} 次。",'',
'接线收入包含在总收入内，不能按净增益解读。对照取自 tempo_runs.csv 的 live 场次，未固定随机种子，不能分离两项改动的贡献。']
report='\n'.join(lines)
(root/'free_report.md').write_text(report+'\n',encoding='utf8')
print(report[report.index('|场次'):])
