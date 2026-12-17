"""Standalone interactive viewer. Show every valid out-of-sample endpoint and classify switches."""
import json,pandas as pd,numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
df=pd.read_parquet(here/'heldout.parquet')
df['match']=df.match.astype(str)
H=[2,5,10,20]
df['tag']=''
g=pd.read_csv(here/'separated.csv')
for row in g[g.past!=g.res].itertuples():
 df.loc[df.match.eq(str(row.match))&df.t.eq(row.t),'tag']='兵 → 野' if row.past==1 else '野 → 兵'
df['name']=df['match']+' · '+df.side.map({0:'天辉',1:'夜魇'})+' · '+df.split.map({'test':'留出','external':'额外'})
cols=['name','t','side','zone','res','tag','x','y','p0','p1','p2']+[f'{v}_{c}{h}' for v in ['true','pred'] for h in H for c in 'xy']
df[['p0','p1','p2']]*=100
R=df[cols].round().values.tolist()
roads=pd.read_csv(here.parents[1]/'pilot/entry/roads.csv')
lines=[np.rint((r[['x','y']].values-128)*128).astype(int).tolist() for _,r in roads.groupby('lane')]
camps=np.rint((pd.read_csv(here.parents[1]/'camps.csv')[['x','y']].values-127.5)*128).astype(int).tolist()
doc="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>敌法师 · 路线预测复核</title><style>
*{box-sizing:border-box}body{font:16px/1.55 system-ui,'Microsoft YaHei',sans-serif;background:#f1f3f0;color:#133937;margin:24px auto;max-width:1100px;padding:0 3%}h1{font-size:30px;margin:6px 0}small,p{color:#4c6464}nav{display:flex;gap:7px;flex-wrap:wrap;margin:1em 0}select,button{font:inherit;border:1px solid #b4c6c1;padding:7px;color:inherit;background:white;border-radius:7px;cursor:pointer;max-width:100%}article{display:grid;grid-template-columns:1.1fr 1fr;gap:18px}section{background:white;border-radius:13px;padding:18px}svg,input{width:100%;border-radius:12px;accent-color:#028077}h2{font-size:19px;margin:4px 0 10px}b{color:#007976}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{padding:8px 2px;border-bottom:1px solid #e0e8e6;text-align:right;font-size:14px}td:first-child,th:first-child{text-align:left}label{display:block;margin:12px 0}progress{width:62%;margin:0 10px;accent-color:#087a72}strong{color:#a55518}#time{font-size:23px} @media(max-width:880px){article{grid-template-columns:1fr}}
</style><small>敌法师　/　10:00 — 15:00　/　离线行为克隆</small><h1>玩家去了哪里，模型猜到了吗？</h1>
<p>39 场未参与训练或选模的比赛，共 10,506 个时刻。每一帧单独预测，下一帧会重新读取录像里的真实局面。模型只接收当前及先前的信息。</p>
<nav><select id="filter"><option>全部</option><option>兵 → 野</option><option>野 → 兵</option><option>劣势路附近</option><option>优势路附近</option></select>
<select id="game"></select><button id="prev">上一个</button><button id="next">下一个</button><button id="zoom">切换全图</button></nav>
<article><div><svg viewBox="0 0 560 560" id="map"></svg>
<small>白点为起点，浅绿实线为玩家位置，橙色虚线为模型预测。小圆环为营地参考点。每条线只连接四个时间点，可能跨越地形或闪烁。</small></div>
<section><h2 id="time"></h2><input id="frame" type="range" min="0" value="0"><small id="position"></small><br><br>
<table><thead><tr><th>秒后</th><th>实际坐标</th><th>预测坐标</th><th>偏差</th></tr></thead><tbody id="coordinates"></tbody></table><br>
<h2>未来 10 秒第一笔兵野收入</h2><div id="resources"></div><b id="truth"></b>
</section></article><p>筛选“兵 → 野”和“野 → 兵”只保留最近 1 秒刚拿到一笔收入，随后间隔 3–10 秒又拿到另一类收入的时刻。优势路、劣势路按距离英雄 1200 以内最近一批已观测线上小兵所在路估计。坐标取整，图中误差与未取整汇总可能略有区别。</p>
<script>
const D=ROWS,roads=LINES,camps=CAMPS,$=id=>document.getElementById(id);
let arr=[],pool=[],wide=false;
function reset(){
 let q=$('filter').value;
 pool=D.filter(r=>q==='全部'||r[5]===q||(q==='劣势路附近'&&r[3]===2)||(q==='优势路附近'&&r[3]===0));
 $('game').replaceChildren(...[...new Set(pool.map(r=>r[0]))].map(n=>new Option(n,n)));
 setgame()
}
function setgame(){
 arr=pool.filter(v=>v[0]===$('game').value);$('frame').max=arr.length-1;$('frame').value=0;show()
}
function show(){
 const n=+$('frame').value,r=arr[n],t=r[1],x=r[6],y=r[7],points=[[x,y]],guess=[[x,y]];
 $('time').textContent=Math.floor(t/60)+':'+String(t%60).padStart(2,'0')+'　'+(r[5]||({'-1':'其他区域',0:'优势路附近',1:'中路附近',2:'劣势路附近'})[r[3]]);
 $('position').textContent='起点 ('+x+', '+y+')　｜　'+(n+1)+' / '+arr.length;
 let tab='';
 for(let j=0;j<4;j++){
  let i=11+2*j,a=[r[i],r[i+1]],b=[r[i+8],r[i+9]];
  points.push(a);guess.push(b);
  tab+='<tr><td>'+[2,5,10,20][j]+'</td><td>'+a.join(', ')+'</td><td>'+b.join(', ')+'</td><td>'+Math.round(Math.hypot(a[0]-b[0],a[1]-b[1]))+'</td></tr>'
 }
 $('coordinates').innerHTML=tab;
 const size=wide?9000:Math.max(2100,...points.concat(guess).map(p=>Math.max(Math.abs(p[0]-x),Math.abs(p[1]-y))))*1.15;
 const pt=p=>[280+(p[0]-(wide?0:x))*280/size,280-(p[1]-(wide?0:y))*280/size];
 const path=(a,c,w,d)=>'<polyline points="'+a.map(pt).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-dasharray="'+d+'"/>';
 const circle=(p,c,rad,fill)=>{let [u,v]=pt(p);return '<circle cx="'+u+'" cy="'+v+'" r="'+rad+'" stroke="'+c+'" fill="'+fill+'" stroke-width="2"/>'};
 let s='<rect width="560" height="560" fill="#102f32"/>';
 s+=roads.map(a=>path(a,'#2f5153',12,'none')).join('')+camps.map(p=>circle(p,'#678087',6,'none')).join('');
 for(let [a,c,d] of [[points,'#64ead1','none'],[guess,'#ffb366','8 6']]){
  s+=path(a,c,3,d);for(let j=1;j<=4;j++)s+=circle(a[j],c,j===4?7:4,j===4?c:'#102f32')
 }
 $('map').innerHTML=s+circle([x,y],'#fff',6,'white');
 const labels=['无收入','线上兵','野怪'];
 $('resources').innerHTML=labels.map((v,i)=>'<label>'+v+'<progress max="100" value="'+r[8+i]+'"></progress>'+r[8+i]+'%</label>').join('');
 $('truth').textContent='实际为'+labels[r[4]]+'　·　模型预测'+labels[r.slice(8,11).indexOf(Math.max(...r.slice(8,11)))];
}
$('frame').oninput=show;$('game').onchange=setgame;$('filter').onchange=reset;
$('zoom').onclick=()=>{wide=!wide;$('zoom').textContent=wide?'切换局部':'切换全图';show()};
for(let [key,k] of [['next',1],['prev',-1]])$(key).onclick=()=>{$('frame').value=(+$('frame').value+k+arr.length)%arr.length;show()};
reset()
</script></html>"""
for k,v in [('ROWS',R),('LINES',lines),('CAMPS',camps)]:doc=doc.replace(k,json.dumps(v,separators=(',',':'),ensure_ascii=False,allow_nan=False))
(here/'路线复核.html').write_text(doc,encoding='utf-8')

