from micro_pool import *
h=pd.read_csv(o/'micro_pool.csv')
def gear(s):
 a=set(s.split(','))
 if a&set('manta sange_and_yasha butterfly basher skadi disperser diffusal_blade maelstrom'.split()):return -1
 return 3 if 'yasha' in a else 2 if 'blade_of_alacrity' in a else 1 if 'boots_of_elves' in a else 0
h['phase']=h['items'].map(gear)
rows=[]
for p in b.glob('micro_*.txt'):
 x=pd.read_csv(p,sep=' ',names='run t level items id unit kill hp x y ux uy dmg ability maxhp'.split())
 for run,g in x.groupby('run'):
  k=g[g.kill==1]
  if len(k)<2 or set(g.id)!=set(k.id):continue
  if (g.drop_duplicates('id').query('unit!="mud_golem_split"').eval('hp<maxhp-5')).any():continue
  v=g[g.kill==0].copy()
  v['kind']=np.where(v.ability<=0,'idota_unknown','iitem_bfury')
  a=metrics(v)
  if not a:continue
  r=g.iloc[0]
  rows.append(dict(game=p.stem,run=run,level=r.level,items=r['items'],x=r.x,y=r.y,combo=','.join(sorted(k.unit)),**a))
a=pd.DataFrame(rows)
a.to_csv(o/'micro_ai.csv',index=False)
pairs=[]
for i,z in a.iterrows():
 u=h[(h.combo==z.combo)&((h.level-z.level).abs()<=1)&(h.phase==gear(z['items']))&(h.extra==0)].copy()
 if not len(u):continue
 u['score']=(u.level-z.level).abs()*3+u['items'].apply(lambda v:len(set(v.split(','))^set(z['items'].split(','))))+u.ench.ne('eitem_enhancement_alert')
 u=u.sort_values('score').drop_duplicates('match').head(5)
 for _,w in u.iterrows():pairs.append(dict(i=i,**{'ai_'+k:v for k,v in z.items()},**{'pro_'+k:v for k,v in w.items()}))
p=pd.DataFrame(pairs)
p.to_csv(o/'micro_pairs.csv',index=False)
print(len(a),len(p))
if len(p):
 p['more']=(p.ai_sw-p.pro_sw)*(p.ai_interval+p.pro_interval)/2
 p['pacecost']=(p.ai_interval-p.pro_interval)*((p.ai_sw+p.pro_sw)/2-1)
 p['delta']=p.ai_sec-p.pro_sec
 m=p.groupby('i').mean(numeric_only=True)
 print(p.pro_match.nunique(),len(m))
 print(m[['ai_sec','pro_sec','ai_sw','pro_sw','ai_interval','pro_interval','ai_coverage','pro_coverage','ai_initial','pro_initial','ai_idle','pro_idle','ai_lastgap','pro_lastgap','more','pacecost','delta']].mean())
 print(a[['run','level','first','sec']].join(m[['delta','pro_sw','ai_sw','pro_coverage','ai_coverage']]).round(2).to_string())
