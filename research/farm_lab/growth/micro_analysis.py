from micro_pool import *
exec((b/'micro_pair.py').read_text(encoding='utf-8-sig').split("rows=[]")[0])
combos=h.combo.value_counts().index
def code(v):
 x=v.split('_')
 return x[0][:3]+''.join(w[0] for w in x[1:])
lookup={','.join(sorted(map(code,c.split(',')))):c for c in combos}
rows=[]
def put(game,i,level,phase,combo,times,cover='',first=''):
 d=np.diff(times)/100
 sw=len(times)
 rows.append(dict(game=game,run=int(i),level=int(level),phase=int(phase),combo=combo,sw=sw,sec=times[-1]/100,interval=d.mean(),pace=np.median(d),idle=np.maximum(0,d-np.median(d)-.06).sum(),lastgap=d[-1],maxgap=d.max(),gaps=','.join(str(round(g,2)) for g in d),coverage=np.mean(list(map(int,cover)))-1 if cover else np.nan,initial=int(cover[0])-1 if cover else np.nan,first=first,splash=cover))
for l in (b/'micro_first.dat').read_text(encoding='utf-8-sig').splitlines():
 i,level,phase,unit,tt=l.split()
 combo=next(c for c in combos if unit in c.split(','))
 put(1,i,level,phase,combo,list(map(int,tt.split(','))))
if (b/'micro_second.dat').exists():
 for l in (b/'micro_second.dat').read_text(encoding='utf-8-sig').splitlines():
  i,level,phase,units,first,sec,cover,gaps=l.split()
  combo=lookup[','.join(sorted(units.split(',')))]
  if gaps=='-':
   rows.append(dict(game=2,run=int(i),level=int(level),phase=int(phase),combo=combo,sw=len(cover),sec=int(sec)/100,interval=int(sec)/100/(len(cover)-1),coverage=np.mean(list(map(int,cover)))-1,initial=int(cover[0])-1,first=first,splash=cover))
   continue
  d=np.array(list(map(int,gaps.split(','))))
  if len(d)+1!=len(cover) or abs(d.sum()-int(sec))>5:raise ValueError(l)
  put(2,i,level,phase,combo,[0,*d.cumsum()[:-1],int(sec)],cover,first)
a=pd.DataFrame(rows)
a.to_csv(o/'micro_ai.csv',index=False)
def compare(tol=0,lv=1,alert=False):
 pairs=[]
 for i,z in a.iterrows():
  u=h[(h.combo==z.combo)&((h.level-z.level).abs()<=lv)&(h.phase>=0)&((h.phase-z.phase).abs()<=tol)&(h.extra==0)].copy()
  if alert:u=u[u.ench.eq('eitem_enhancement_alert')]
  if not len(u):continue
  u['score']=(u.level-z.level).abs()*2+(u.phase-z.phase).abs()*4+u.ench.ne('eitem_enhancement_alert')+u['items'].str.contains('corrosion|wraith_band')*.5
  u=u.sort_values('score').drop_duplicates('match').head(5)
  for _,w in u.iterrows():pairs.append(dict(i=i,**{'ai_'+k:v for k,v in z.items()},**{'pro_'+k:v for k,v in w.items()}))
 p=pd.DataFrame(pairs)
 p['more']=(p.ai_sw-p.pro_sw)*(p.ai_interval+p.pro_interval)/2
 p['pacecost']=(p.ai_interval-p.pro_interval)*((p.ai_sw+p.pro_sw)/2-1)
 p['delta']=p.ai_sec-p.pro_sec
 m=p.groupby('i').mean(numeric_only=True)
 assert np.allclose(m.delta,m.more+m.pacecost)
 print(tol,lv,alert,len(m),len(p),p.pro_match.nunique(),m[['ai_sec','pro_sec','ai_sw','pro_sw','ai_interval','pro_interval','ai_idle','pro_idle','ai_lastgap','pro_lastgap','more','pacecost','delta']].mean().round(3).to_dict())
 return m,p
compare(1)
compare(0,0)
compare(0,1,True)
m,p=compare()
p.to_csv(o/'micro_pairs.csv',index=False)
z=a[['game','run','level','phase','sec','sw','coverage']].join(m[['pro_sec','delta','pro_sw','pro_coverage','pro_initial','more','pacecost']])
print(z.round(2).to_string())
print(m[m.ai_game==2][['ai_coverage','pro_coverage','ai_initial','pro_initial','delta','more','pacecost']].mean())
z.to_csv(o/'micro_diff.csv',index=False)
