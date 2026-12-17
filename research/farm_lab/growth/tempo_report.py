from pathlib import Path
import csv, statistics
root=Path(__file__).resolve().parent/'oracle'
def load(name):
    with (root/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
runs=load('tempo_runs.csv')
data=load('tempo_errors.csv')
lines=['# 敌法师清野计时实验','',
'本地双 AI，10–20 分钟，仅计兵线和野怪击杀金币。旧版选路时新版只预测。两者沿用相同赶路、落点与闪烁估计，均只执行 60 秒规划的首站。新版根据营地血量、护甲、蓝量、分布与英雄攻击间隔估算攻击次数和用时，保留两成旧清野估计。未做跨局权重更新。','',
'| 选路 | 阶段 | 次数 | 旧误差秒 | 新误差秒 | 新版更准次数 | 新版偏差秒 |','|---|---|---:|---:|---:|---:|---:|']
for mode,label in [('shadow','旧版'),('live','新版')]:
    batch=[r for r in runs if r['mode']==mode]
    if not batch: continue
    for r in batch:
        assert int(r['total'])==int(r['lane'])+int(r['neutral'])
        counts={e['phase']:int(e['n']) for e in data if e['run']==r['run']}
        assert counts['pre']+counts['post']==counts['all']>=counts['full']
    for phase,name in [('pre','狂战前'),('post','狂战后'),('full','击杀数等于初始数'),('all','全部有效')]:
        rows=[e for e in data if e['phase']==phase and e['run'] in [r['run'] for r in batch]]
        n=sum(int(e['n']) for e in rows)
        def weighted(k):return sum(float(e[k])*int(e['n']) for e in rows)/n
        wins=sum(int(e['win']) for e in rows)
        lines.append(f"| {label} | {name} | {n} | {weighted('old'):.2f} | {weighted('new'):.2f} | {wins} | {weighted('bias'):+.2f} |")
lines+=['','同一决策对照两版从选定营地到末次目标击杀的平均绝对误差。偏差为预测减实际，负数表示低估。击杀数相同不能保证单位身份相同。未击杀目标或没有记录到首伤的片段不纳入。控制台手工转录，均值按次数加权，末位可能有误。','']
for r in runs:
    lines.append(f"- {r['run']} 获得 {r['total']} 金，其中兵线 {r['lane']}、野怪 {r['neutral']}。{r['plans']} 次规划中有 {r['switch']} 次首站不同。")
lines+=['','首伤前包括赶路和起手，首伤后截止于末次目标击杀。计时误差不能直接换算为金币。不同局没有固定相同随机状态。']
live=[r for r in runs if r['mode']=='live']
baseline=load('exit_runs.csv')
def mean(rows,k):return statistics.mean(int(r[k]) for r in rows)
if live:
    a,b=mean(baseline,'total'),mean(live,'total')
    lines+=['',f"旧版历史 {len(baseline)} 场均值 {a:.1f} 金，新版 {len(live)} 场均值 {b:.1f} 金，变化 {b/a-1:+.1%}。兵线变化 {mean(live,'lane')-mean(baseline,'lane'):+.1f}，野怪变化 {mean(live,'neutral')-mean(baseline,'neutral'):+.1f}。"]
for phase in ('pre','post','all'):
    subset=[e for e in data if e['phase']==phase]
    n=sum(int(e['n']) for e in subset)
    old,new=[sum(int(e['n'])*float(e[k]) for e in subset)/n for k in ('old','new')]
    lines.append(f"- {phase} 共 {n} 次，误差从 {old:.2f} 秒到 {new:.2f} 秒。")
for r in runs:
    allrow,full=[next(e for e in data if e['run']==r['run'] and e['phase']==k) for k in ('all','full')]
    n=int(allrow['n'])-int(full['n'])
    if n:
        err=float(allrow['new'])*int(allrow['n'])
        diff=err-float(full['new'])*int(full['n'])
        lines.append(f"- {r['run']} 数量不符的 {n} 次，平均误差约 {diff/n:.1f} 秒，占该局新版绝对误差总和的 {diff/err:.0%}。")
note=root/'tempo_notes.md'
if note.exists():lines+=['',note.read_text(encoding='utf-8-sig')]
(root/'tempo_report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
