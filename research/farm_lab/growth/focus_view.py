from pathlib import Path
import pandas as pd,json
b=Path(__file__).resolve().parent/'oracle'
data=[]
for k in ['first','mid']:
 a=pd.read_csv(b/f'focus_{k}.csv')
 data.append(a.to_dict('records'))
doc="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>敌法师 · 清野对照</title>
<style>body{margin:5% auto;padding:0 5%;max-width:960px;background:#111d29;color:#d5e4f0;font:16px system-ui}small,p{color:#a5bdce;line-height:1.65}h1{font-size:30px}button{font:inherit;color:inherit;border:1px solid #456;padding:8px 14px;background:#182d3d;border-radius:6px;margin:0 5px 8px 0;cursor:pointer}button.active{background:#7de3c5;color:#10252b}section{padding:14px 0;border-bottom:1px solid #344652;display:grid;grid-template-columns:80px 1fr 80px;gap:6px;align-items:center}i{display:block;background:#9bacbf;height:7px;margin:5px 0}i+i{background:#7de3c5}strong{text-align:right;font-variant-numeric:tabular-nums}span{color:#7de3c5}summary{cursor:pointer}details{grid-column:2/4}table{font-size:14px;width:100%;text-align:left}</style>
<p>敌法师　/　12 级　/　60 对实机测试</p><h1>五刀规划节省了多少时间？</h1>
<div id="tabs"></div><small>灰色为就近攻击，<span>绿色为五刀规划</span>。右侧正值代表节省的秒数。展开每组可看不同站位下的刀数。</small><main></main>
<p>从首击到末击，不含接近时间。第一批为智力假腿，第二批切换敏捷假腿、旋转站位且每只野怪加 60 点生命。每种组合每批 3 对。逐组数据为控制台人工转录近似值。</p>
<script>
const data=DATA,names=NAMES;
function view(j){
 document.querySelector('#tabs').innerHTML=['两批合计','第一批','第二批'].map((x,i)=>'<button class="'+(i==j?'active':'')+'" onclick="view('+i+')">'+x+'</button>').join('');
 const v=j?data[j-1]:data.flat();
 const groups=names.map((name,k)=>{let d=v.filter(x=>(x.id-1)%10==k),avg=f=>d.reduce((z,x)=>z+x[f],0)/d.length;return {name,d,a:avg('old_s'),b:avg('new_s')}}).sort((x,y)=>y.a-y.b-x.a+x.b);
 document.querySelector('main').innerHTML=groups.map(({name,d,a,b})=>'<section><b>'+name+'</b><div><i style="width:'+a*11+'%"></i><i style="width:'+b*11+'%"></i></div><strong>'+(a>b?'+':'')+(a-b).toFixed(2)+' 秒</strong><details><summary>'+a.toFixed(2)+' → '+b.toFixed(2)+' 秒</summary><table><tr><th>批次 / 编号</th><th>秒数</th><th>刀数</th></tr>'+d.map(x=>'<tr><td>'+(data[0].includes(x)?1:2)+' / '+x.id+'</td><td>'+x.old_s+' → '+x.new_s+'</td><td>'+x.old_hits+' → '+x.new_hits+'</td></tr>').join('')+'</table></details></section>').join('')
}view(0)</script>"""
(b/'focus.html').write_text(doc.replace('DATA',json.dumps(data)).replace('NAMES',json.dumps(pd.read_csv(b/'focus_kits.csv').name.tolist())),encoding='utf8')
