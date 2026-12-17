from route33 import *
def read(name):return pd.read_csv(R0/(name+'.csv'))
a=read('segments');a=a[a.group.isin(['传奇','冠绝'])].copy()
m=read('mobs');u=read('tracks');me=read('meetings')
def pack(d):return json.loads(d.to_json(orient='records',force_ascii=False,double_precision=4))
def arr(d):return d.round(3).values.tolist()
cases=[]
for r in pack(a):
 id=r['rid'];r['track']=arr(u[u.rid==id][['dt','x','y']]);r['kill']=pack(m[m.rid==id]);r['meets']=pack(me[(me.rid==id)&(me.dt>=0)&(me.dt<=r['duration'])])
 cases.append(r)
roads=[arr(w[['x','y']]) for _,w in pd.read_csv('pilot/entry/roads.csv').groupby('lane')]
data=json.dumps(dict(cases=cases,roads=roads,camps=camps.tolist()),ensure_ascii=False,separators=(',',':'),allow_nan=False)
(R0/'兵野路线.html').write_text(Path('route33_view.html').read_text(encoding='utf-8-sig').replace('DATA_PLACEHOLDER',data),encoding='utf8')
a['sync']=a.linked_lead-a.d;a['middle']=a.b+a.c;a['share']=a.middle/a.duration
sub=a[a.op==1]
subsets=[]
for lab,d in [('上轮',sub),('上轮回原路',sub[sub.same==1]),('23至43秒',a[a.duration.between(23,43)]),('全部无交战',a)]:
 w=d.groupby('group').agg(n=('rid','size'),games=('match','nunique'),total=('duration','median'),hit=('a','median'),inside=('middle','median'),share=('share','median'),return_time=('d','median'),gold=('cash','median'),multi=('camps',lambda s:(s>=2).sum()),verified=('linked_dt','count'),dist=('linked_to_last','median'),wait=('linked_lead','median'))
 w['sample']=lab;subsets.append(w.reset_index())
dump(pd.concat(subsets),'compare')
k='rid match hero group t lane op duration cash a middle d x y path first_dt first_x first_y next_lane linked_dt linked_x linked_y final_camp linked_to_last linked_lead sync x1 y1'.split()
v=a[k].copy()
v.columns='片段 比赛 英雄 分段 最后正补秒 原路 上轮样本 总秒数 野怪收入 到首次打野秒 首次打野到最后击杀秒 最后击杀到接线秒 补兵X 补兵Y 营地首次击杀顺序 原路新交汇相对秒 原路交汇X 原路交汇Y 实接分路 实接兵最近交汇相对秒 交汇X 交汇Y 末次击杀所属营地 距最后营地格数 交汇后接线秒 末次击杀相对交汇秒 实接X 实接Y'.split()
dump(v,'路线坐标')
