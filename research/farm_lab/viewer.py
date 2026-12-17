from storage import *
payload=(CACHE/'viewer.json').read_text(encoding='utf8')
roads=pd.read_csv(HERE/'roads_train.csv')
road=roads[roads.lane==0][['x','y']].values.round(2).tolist()
html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>上路交汇实验 · 一号位发育研究</title>
<style>
*{box-sizing:border-box}body{background:#0c151b;color:#edf4f1;margin:0 auto;padding:24px;max-width:1310px;font:15px/1.6 'Microsoft Yahei',sans-serif}h1{font-size:26px;letter-spacing:.04em;margin:3px 0}small,p{color:#a9bdc7}header,nav,.row,.ctrl{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap}select,button{background:#233641;color:white;cursor:pointer;border:1px solid #40535d;border-radius:6px;padding:9px 12px;font:inherit}nav{margin:18px 0 14px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:15px}section{background:#14242d;border:1px solid #283e48;border-radius:9px;padding:13px 17px}canvas{width:100%;display:block;aspect-ratio:1.34}b{color:#fdd98e}em{font-style:normal;color:#5ee0c5}i{color:#ff8c7b;font-style:normal}.ctrl{padding:14px 0}input{flex:1;accent-color:#61e5c2;min-width:130px}#time{font:20px monospace;color:#fff}p{margin:10px 0;font-size:14px}.legend{font-size:13px;color:#b6cbd4}.stat{font-size:14px;margin:8px 0}#note{padding:10px 15px;border-left:3px solid #6cdacb;background:#14242d}button:hover{background:#335260}@media(max-width:780px){.grid{grid-template-columns:1fr}body{padding:12px}select{max-width:100%}}
</style>
<header><div><small>一号位发育研究　 /　 兵线实验 01</small><h1>下一波兵在哪里交汇？</h1></div><select id="scenario" aria-label="比赛片段"></select></header>
<nav><div class="legend"><em>● 天辉兵</em>　<i>● 夜魇兵</i>　□ 防御塔　<b>◇ 该窗口首次新兵交汇</b>　＋ 营地中心</div><label>假设对手动作　<select id="mode"></select></label></nav>
<div class="grid">
<section><div class="row"><strong>录像观测</strong><b id="real"></b></div><canvas id="obs" width="1072" height="800"></canvas><div class="stat" id="player"></div></section>
<section><div class="row"><strong>从同一时刻模拟</strong><b id="pred"></b></div><canvas id="sim" width="1072" height="800"></canvas><div class="stat" id="impact"></div></section>
</div>
<div class="ctrl"><button id="play">播放</button><button id="back">−1 秒</button><input type="range" min="0" max="30" value="0" id="sec" aria-label="已过秒数"><button id="next">+1 秒</button><span id="time"></span></div>
<div id="note"></div>
<p id="live"></p>
<p>只显示上路局部。左图白点和虚线是录像中一号位与已走过的路线，紫点是信使，超出范围时隐藏。右图虚线圆为假设作用区。金色菱形始终标记整段结果，不作为模型输入。圆点叠在一起时可将鼠标移到图上查看单位数量和血量。</p>
<p>每秒显示一次，单次向前计算 30 秒。交汇按两边相距不超过 6 格且有新兵群到场判定。只模拟起点已经激活的兵，未加入完整仇恨、碰撞、弹道和后续出生。营地数是录像中归到该营地的存活单位，距离为直线格数。该实验不提供刷钱路线排名。</p>
<script>
const data=__DATA__,path=__ROAD__,el=id=>document.getElementById(id);
const clock=t=>Math.floor(t/60)+":"+String(t%60).padStart(2,'0'), pt=p=>p?'+'+p[0]+' 秒　('+p[1].toFixed(1)+', '+p[2].toFixed(1)+')':'窗口内无交汇';
let s,a,t,timer;
const pos=(x,y)=>[(x-64)*5.6+12,(187-y)*5+10],side=['#58ddbe','#ff8878'];
function draw(id,units,mark){
 let can=el(id),g=can.getContext('2d');g.setTransform(2,0,0,2,0,0);g.clearRect(0,0,536,400);g.font='11px Microsoft Yahei';
 const line=(p,c,w,dash=[])=>{g.strokeStyle=c;g.lineWidth=w;g.setLineDash(dash);g.beginPath();p.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.stroke();g.setLineDash([])};
 const dot=(p,c,r)=>{g.fillStyle=c;g.beginPath();g.arc(...p,r,0,7);g.fill();g.lineWidth=.7;g.strokeStyle='#0c151b';g.stroke()};
 for(let v=70;v<=180;v+=10){let [x,y]=pos(v,v);line([[x,18],[x,383]],'#213841',.7);line([[20,y],[522,y]],'#213841',.7);g.fillStyle='#7b98a6';g.fillText(v,x-7,396);if(v>=120)g.fillText(v,0,y+4)}
 line(path.map(p=>pos(...p)),'#29434c',14);line(path.map(p=>pos(...p)),'#59717a',1,[3,5]);
 for(let [team,x,y] of s.towers){let [u,v]=pos(x,y);g.strokeStyle=side[team];g.lineWidth=1.5;g.strokeRect(u-5,v-5,10,10)}
 for(let [x,y] of [[90,158],[96,164]]){let [u,v]=pos(x+.5,y+.5);line([[u-4,v],[u+4,v]],'#e8b468',1.7);line([[u,v-4],[u,v+4]],'#e8b468',1.7);g.fillStyle='#e8b468';g.fillText(x+','+y,u+6,v+4)}
 if(id=='sim'&&el('mode').selectedIndex>0){g.strokeStyle='#b7a5ff';g.setLineDash([3,3]);g.beginPath();g.ellipse(...pos(...s.anchor),28,25,0,0,7);g.stroke();g.setLineDash([])}
 for(let [k,b,x,y,hp] of units)dot(pos(x,y),side[b],2.1+Math.min(2.2,hp/300));
 if(id=='obs'){line(s.trail.slice(0,t+1).map(o=>pos(...o.h)),'#f5f6ef',1.7,[3,2]);dot(pos(...s.trail[t].h),'#fff',5);dot(pos(...s.trail[t].c),'#b892fc',4)}
 if(mark){let [u,v]=pos(mark[1],mark[2]);line([[u,v-10],[u+10,v],[u,v+10],[u-10,v],[u,v-10]],'#ffe091',2.3)}
 can.onmousemove=e=>{let r=can.getBoundingClientRect(),x=(e.clientX-r.left)*536/r.width,y=(e.clientY-r.top)*400/r.height;let near=units.filter(z=>{let [u,v]=pos(z[2],z[3]);return Math.hypot(x-u,y-v)<10});can.title=near.map(z=>(z[1]?'夜魇':'天辉')+'  '+z[4]+' HP  ('+z[2]+', '+z[3]+')').join(String.fromCharCode(10))||'附近无兵'};
}
function update(){
 t=+el('sec').value;a=s.arms[el('mode').selectedIndex];let h=s.trail[t];
 el('time').textContent=clock(s.q+t)+'　+'+t+' s';el('real').textContent=pt(s.real);el('pred').textContent=pt(a.pred);
 draw('obs',s.actual[t],s.real);draw('sim',a.trajectory[t],a.pred);
 el('player').textContent='敌法师 Lv.'+h.level+'　血量 '+h.hp+'　魔法 '+h.mana+'　钱包 '+h.wallet+'　净资产 '+h.nw;
 el('impact').textContent='已命中 '+a.attacks.filter(z=>z[0]<t).length+' 次　'+(a.pred?'交汇点距两营 '+[[90.5,158.5],[96.5,164.5]].map(([x,y])=>Math.hypot(a.pred[1]-x,a.pred[2]-y).toFixed(1)).join(' / ')+' 格':'暂无交汇点');
 el('live').textContent='录像营地　'+h.camps.map(([n,hp],i)=>(i?'(96,164)':'(90,158)')+'　'+n+' 只，合计 '+hp+' HP').join('　　 ');
 el('note').textContent=(s.real&&a.pred?'相对录像，预测时间差 '+(a.pred[0]-s.real[0])+' 秒，坐标相差 '+Math.hypot(a.pred[1]-s.real[1],a.pred[2]-s.real[2]).toFixed(1)+' 格。':'')+['双方小兵和现存塔自行推进。','固定点每秒最多攻击一次，单次 90 有效伤害，仅打残血兵。','同样的攻击预算，允许补掉残血友军。','作用范围内优先打低血量敌兵。','击杀两个敌兵后停止。','第六秒后才开始持续打兵。','假设区域伤害连续生效，兵可离开范围。','假设敌兵短暂停步 3.6 秒，不另加伤害。','同时加入区域伤害和短暂停步。这是根据本段构造的敏感性测试，未校准真实技能。'][el('mode').selectedIndex];
}
function stop(){clearInterval(timer);timer=null;el('play').textContent='播放'}
function change(){stop();s=data[el('scenario').selectedIndex];el('mode').replaceChildren(...s.arms.map(a=>new Option(a.name)));el('sec').value=0;update()}
el('scenario').replaceChildren(...data.map(o=>new Option(o.tag+'　'+o.match+'　'+clock(o.q))));el('scenario').onchange=change;el('mode').onchange=update;el('sec').oninput=update;
for(let k of ['next','back'])el(k).onclick=()=>{stop();el('sec').value=t+(k=='next'?1:-1);update()};
el('play').onclick=()=>{if(timer)return stop();if(t==30){el('sec').value=0;update()}el('play').textContent='暂停';timer=setInterval(()=>{el('sec').value=++t;update();if(t==30)stop()},600)};change();
</script></html>"""
(HERE/'上路交汇实验.html').write_text(html.replace('__ROAD__',json.dumps(road)).replace('__DATA__',payload),encoding='utf8')

