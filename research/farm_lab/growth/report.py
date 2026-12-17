from pathlib import Path
import json
b=Path(__file__).resolve().parent
s=json.loads((b/'session01.json').read_text(encoding='utf-8-sig'))
rows=(b/'ab.txt').read_text(encoding='utf-8-sig').splitlines()
hud=int(rows[-1])
a=[row.split() for row in rows[:-1]]
assert len(a)==12 and all(len(r[0])==6 and set(r[0])<=set('01234') for r in a)
def count(i):
 return [int(v) for r in a[i::2] for v in r[0]]
old,new=count(0),count(1)
assert sum(old)+sum(new)==hud
out="""# 双敌法师成长训练与狂战斧正补测试

## 连续训练

使用 farm_growth，10–20 分钟，保留原双 AI 半区边界、双一塔移除、英雄无敌、双方各自奖励。10 分钟开放经验、基础技能升级和物品成长，天赋暂未配置。路线继续按 30 秒奖励选三套策略，当前先验已纳入本轮。双方从 7 级、平均攻击 98、309 金开始。按录像每分钟约 88 金模拟被动收入。购买顺序固定，游戏物品价格经实际扣款核对，阔剑与狂战斧卷轴一起送，其余分别按 21 秒送达。没有模拟信使被击杀或堵路。

|角色|狂战斧到手|20 分钟等级|平均攻击|上路正补|野怪击杀|扣除被动后的收入|剩余金币|
|---|---:|---:|---:|---:|---:|---:|---:|
"""
for k,name in [('3','己方'),('2','对方')]:
 r=s['teams'][k]
 out+=f"|{name}|{round(r['bf'])//60}:{round(r['bf'])%60:02}|{r['level']}|{r['panel']}|{r['lane']}|{r['neutral']}|{r['earned']}|{r['cash']}|\n"
out+="""
双方都合成狂战斧、大魔棒和夜叉，各花费 3550 金。收入按余额加支出减开局钱和被动收入计算，可能包含其他路摧毁防御塔的全队奖励。两方均有少量边界纠正。仅跑完一局，未据此评价路线强弱。

## 狂战斧配对测试

farm_growth_ab 使用第三阶段 B 轮的 36 组兵线，含 12 波满血、24 波混合血量，每侧均为三近战一远程。固定 7 级、同一装备和狂战斧，交替执行新旧策略，游戏伤害与仇恨随机。该测试单独验证补刀，不影响连续训练。旧策略为第三阶段 B 轮候选 2。新策略动态估算主目标可击杀血量，按英雄与小兵坐标估算溅射覆盖，优先同时击杀并降低打残友军集火目标的倾向。范围、伤害和护甲计算均为近似。此对照同时改变伤害阈值与选目标方式，无法分开归因。

|策略|全部正补|正补率|满血波正补|混合血量波正补|全补波数|
|---|---:|---:|---:|---:|---:|
"""
for name,x in [('旧',old),('新',new)]:
 full=sum(x[::3])
 out+=f'|{name}|{sum(x)}/144|{sum(x)/144:.1%}|{full}/48|{sum(x)-full}/96|{x.count(4)}/36|\n'
out+=f"\n逐波对照，新策略多补 {sum(x>y for x,y in zip(new,old))} 波，少补 {sum(x<y for x,y in zip(new,old))} 波。\n"
out+="""
[连续训练记录](session01.json) · [配对正补记录](ab.txt) · [溅射估算](cleave.lua) · [购物与成长](economy.lua)

记录从控制台人工转录，配对记录每两行为同一批六波，旧策略在前，每位数字是一波的正补数，末行是 HUD 总数。运行 save.py、build.py、ab.py、report.py 分别汇总路线奖励、部署连续训练、部署独立测试、核对正补与生成此报告。
"""
(b/'README.md').write_text(out,encoding='utf8')
print(out[-460:])
