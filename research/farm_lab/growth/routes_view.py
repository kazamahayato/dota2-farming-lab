import pandas as pd,numpy as np
from pathlib import Path
o=Path(__file__).resolve().parent/'oracle'
s=pd.read_csv(o/'sites.csv')
xy=dict(zip(s.site,zip(s.x,s.y)));xy['L']=(-6220,4560)
a=pd.read_csv(o.parent/'ai69.txt',sep=' ',names=['t','site'],encoding='utf-8-sig')
a=a[a.site.ne(a.site.shift())]
h=pd.read_csv(o/'events.csv')
q=pd.read_csv(o.parent/'audit_minutes.csv')
h=h[h.n>0].copy()
h['minute']=h.t//60*60
h=h.merge(q[['match','t']].rename(columns={'t':'minute'}))
w=h.groupby(['match','minute']).site.agg(''.join)
w=w[w.str.contains('[BD]')&~w.str.contains('X')]
print(len(w),w.str.contains('[AC]').sum(),w.str.contains('F').sum(),w.str.contains('L').sum())
w.to_csv(o/'paths.csv')
h=h[(h.match==9145868872)&(h.minute==840)]
def clock(t):return '%02d:%02d'%divmod(int(t),60)
def point(x,y):return (42+(x+7000)*.068,42+(8200-y)*.068)
def panel(name,z,note):
 dots=[];items=[]
 for i,r in enumerate(z.itertuples(),1):
  x,y=(r.x,r.y) if hasattr(r,'x') else xy[r.site]
  u,v=point(x,y);dots.append(f'{u:.1f},{v:.1f}')
  items.append(f'<tr><td>{i}</td><td>{clock(r.t)}</td><td>{r.site}</td><td>{x:.0f}, {y:.0f}</td></tr>')
 svg='<svg viewBox="0 0 650 405"><polyline fill="none" stroke="#e89857" stroke-width="3" points="'+' '.join(dots)+'"/>'
 for k,(x,y) in xy.items():
  if k in 'HK':continue
  u,v=point(x,y)
  svg+=f'<circle cx="{u}" cy="{v}" r="6" fill="#80cfc0"/><text x="{u+10}" y="{v-9}" fill="#b6d6e8">{k}</text>'
 for i,d in enumerate(dots,1):
  u,v=map(float,d.split(','));u+=sum(e==d for e in dots[:i-1])*25
  svg+=f'<circle cx="{u}" cy="{v}" r="12" fill="#ffc27c"/><text text-anchor="middle" x="{u}" y="{v+5}">{i}</text>'
 return '<section><h2>'+name+'</h2>'+svg+'</svg><table><tr><th>顺序</th><th>时间</th><th>点</th><th>坐标</th></tr>'+''.join(items)+'</table><p>'+note+'</p></section>'
html="""<!doctype html><meta charset=utf-8><title>敌法师路线对照</title><style>body{background:#0c1a28;color:#edfaf7;font:16px system-ui;margin:4%}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(325px,1fr));gap:16px}section{padding:18px;background:#15293b;border-radius:14px}table{width:100%;text-align:left;font:15px monospace}td,th{padding:6px;border-bottom:1px solid #345}p{color:#aecad5;line-height:1.7}h2{font-size:19px;color:#84dfce}</style><h1>敌法师　14:00–15:00</h1><p>橙色数字按时间排序，青色点是参考营地，L 是固定接线参考点。连线只表示先后顺序。重复点的编号稍作错开。</p><main>"""
for f,label in [('hp','模型 · 每波 171 金'),('hp_miss','模型 · 每波 128 金')]:
 r=pd.read_csv(o/(f+'.csv')).rename(columns={'start':'t'})
 print(f,r.site.value_counts().to_dict(),r.groupby(r.t//60).site.agg(''.join).tolist())
 html+=panel(label,r[r.t.between(840,899)],'按开始清理时间，允许跨分钟结束。')
html+=panel('冠绝 · 9145868872',h,'按首次命中坐标，录像中两次接线位置不同。单分钟示例，非平均表现。')
html+=panel('当前 AI · stack01',a[(a.t>=840)&(a.t<900)],'手抄决策时间，连续同目标已合并。坐标为目标参考点，实际击杀位置未记录。')
(o/'routes.html').write_text(html+'</main>',encoding='utf8')

