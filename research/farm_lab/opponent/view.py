"""Offline, interactive verification of paired no-PvP fragments; labels only, no player IDs."""
import json, html
from analysis import q,here
from measure import geo,cache
def obj(view):
 return json.loads(view.to_json(orient='records',double_precision=2,force_ascii=False))
rows=obj(q['match rank lane slot t am_duration first_dt hero_def respond_role meet_x meet_y x y def_x def_y next_x next_y next_from_hit gap jungle_gap early'.split()].sort_values(['match','t']))
roads=[[[round((x-128)*128),round((y-128)*128)] for x,y in zip(g.x,g.y)] for g in geo]
towers=json.loads((cache/'9143741984.state').read_bytes())['towers']
towers=[[(t['x']-127.5)*128,(t['y']-127.5)*128] for t in towers if 'tower1' in t['name']]
doc="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>敌法师接线 · 录像对照</title><style>
*{box-sizing:border-box}body{background:#f3f4ef;color:#153434;margin:0 auto;padding:4vw;max-width:1160px;font:16px/1.6 system-ui,"Microsoft YaHei",sans-serif}h1{font-size:clamp(24px,4vw,37px);margin:.3em 0}small,p{color:#466365}select,button{background:white;border:1px solid #b2beb6;padding:10px;border-radius:6px;color:inherit;font:inherit;max-width:100%}button{cursor:pointer}nav{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}article{display:grid;grid-template-columns:1fr 1fr;gap:22px}svg{background:#102d30;border-radius:12px;width:100%}section{padding:20px;background:white;border-radius:12px}h2{font-size:21px;margin:0 0 16px}li{margin:12px 0}ul{padding-left:18px}b{font-variant-numeric:tabular-nums}#legend div{border-bottom:1px solid #e3e8e2;padding:8px 0;display:flex;justify-content:space-between;gap:8px}em{font-style:normal;color:#377769;font-weight:bold;letter-spacing:1px} @media(max-width:800px){article{grid-template-columns:1fr}}
</style>
<em>10:00 — 15:00　/　录像复核</em><h1>敌法师打完这波兵，对方何时接线？</h1>
<p>筛选敌法师首次打兵前 5 秒至后 30 秒未参与英雄伤害的片段。每次跟踪同路、同批出发的己方小兵。</p>
<nav><select id="mode"><option value="all">全部片段</option><option value="first">下波交汇前有接线</option><option value="later">交汇后才接线</option><option value="none">未观测到接线</option></select><select id="pick"></select><button id="prev">上一个</button><button id="next">下一个</button></nav>
<article><div><svg viewBox="0 0 520 520" id="map"></svg><small>世界坐标，北朝上。灰线表示兵线参考路径，方块标出一塔原址。字母标出事件位置。</small></div><section><h2 id="title"></h2><div id="legend"></div><ul id="log"></ul></section></article>
<p>交汇点按这批己方兵与同路敌兵第一次相距不超过 600 单位的中点估计。A、B 是受击小兵坐标。B 在整批兵的追踪期内寻找，可能落在无英雄伤害窗口外。回线间隔从敌法师最后一次打这波兵起算，最多观察 60 秒。没有匹配到对方出手时，仍可能存在漏记。</p>
<script>
const data=DATA,roads=ROADS,towers=TOWERS,$=id=>document.getElementById(id);
const format=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0')+'.'+Math.floor(t*10+1e-6)%10;
const xy=(x,y)=>[260+x/32,260-y/32], lane={top:'上路',bot:'下路',mid:'中路'};
let arr=[];
function filter(){
 const m=$('mode').value;
 arr=data.filter(x=>m==='all'||(m==='first'&&x.early===1)||(m==='later'&&x.early===0&&x.first_dt!==null)||(m==='none'&&x.first_dt===null));
 $('pick').replaceChildren(...arr.map((r,i)=>new Option((i+1)+' / '+arr.length+'　'+r.match+'　'+format(r.t),i)));
 $('pick').selectedIndex=Math.max(0,arr.findIndex(x=>x.match===9143741984&&Math.abs(x.t-689)<1));show()
}
function show(){
 const r=arr[$('pick').selectedIndex];if(!r)return;
 $('title').textContent=r.rank+' · '+(r.slot<5?'天辉':'夜魇')+' · '+lane[r.lane];
 const tags=[['M','本波交汇',r.meet_x,r.meet_y,'#a7b9bb'],['A','敌法师首次出手',r.x,r.y,'#ffd26f'],['B','对方首次接线',r.def_x,r.def_y,'#fd917f'],['N','下波交汇',r.next_x,r.next_y,'#6fe8d2']];
 let svg=roads.map(path=>'<polyline points="'+path.map(v=>xy(...v).join(',')).join(' ')+'" fill="none" stroke="#416165" stroke-width="7"/>').join('');
 for(const v of towers){const [x,y]=xy(...v);svg+='<rect x="'+(x-4)+'" y="'+(y-4)+'" width="8" height="8" fill="#93a7a9"/>'}
 let legend='';
 for(const [tag,label,a,b,c] of tags){
 legend+='<div><span>'+tag+'　'+label+'</span><b>'+(a===null?'未观测到':Math.round(a)+'，'+Math.round(b))+'</b></div>';
 if(a===null)continue;
 const [x,y]=xy(a,b),dx=(x>260?-1:1)*(tag==='A'||tag==='B'?32:61),dy=tag==='M'?-36:tag==='A'?-12:tag==='B'?23:42;
 svg+='<path stroke="'+c+'" d="M'+x+','+y+' l'+dx+','+dy+'"/><circle cx="'+x+'" cy="'+y+'" r="4" fill="'+c+'"/><text x="'+(x+dx)+'" y="'+(y+dy+5)+'" text-anchor="middle" fill="'+c+'" stroke="#102d30" stroke-width="4" paint-order="stroke" font-size="18" font-weight="bold">'+tag+'</text>'
 }
 $('map').innerHTML=svg;$('legend').innerHTML=legend;
 const seq=[[0,'敌法师首次打兵'],[r.am_duration,'敌法师最后一次打这波兵']];
 if(r.first_dt!==null)seq.push([r.first_dt,'对方 '+r.respond_role+' 号位 '+r.hero_def+' 首次接线']);
 if(r.next_from_hit!==null)seq.push([r.next_from_hit,'下一批己方兵交汇']);
 if(r.gap!==null)seq.push([r.gap+r.am_duration,'敌法师再打同路更新一波兵，间隔 '+r.gap.toFixed(1)+' 秒，期间野怪收入 '+r.jungle_gap+' 金']);
 $('log').replaceChildren(...seq.sort((a,b)=>a[0]-b[0]).map(([dt,s])=>{let el=document.createElement('li');el.textContent=format(r.t+dt)+'　'+s;return el}))
}
$('mode').onchange=filter;$('pick').onchange=show;
for(let [id,n] of [['prev',-1],['next',1]])$(id).onclick=()=>{$('pick').selectedIndex=($('pick').selectedIndex+n+arr.length)%arr.length;show()};
filter()
</script></html>"""
for key,val in [('DATA',rows),('ROADS',roads),('TOWERS',towers)]:
 doc=doc.replace(key,json.dumps(val,ensure_ascii=False,allow_nan=False).replace('<','\\u003c'))
(here/'接线复核.html').write_text(doc,encoding='utf8')

