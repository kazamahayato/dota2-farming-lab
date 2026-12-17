from micro_pool import *
import re
exec((b/'micro_pair.py').read_text(encoding='utf-8-sig').split("rows=[]")[0])
sets=re.findall(r'\{("[a-z_]",?.*?)\}',"")
names=[','.join(sorted(re.findall('"([a-z_]+)"',l))) for l in (b/'focus_lab.lua').read_text(encoding='utf-8-sig').splitlines()[1:11]]
h['kit']=h.combo.map(dict(zip(names,range(1,11))))
ai=pd.read_csv(o/'focus_mid.csv')
ai=ai.groupby((ai.id-1)%10+1).mean()
for k,v in {'strict':h.phase==1,'exactlvl':(h.phase==1)&(h.level==12),'no_corrosion':(h.phase==1)&~h['items'].str.contains('corrosion|wraith_band|diadem'),'late':(h.phase==1)&(h.t>=900),'wide':h.phase.between(0,2)}.items():
 w=h[v&h.level.between(11,13)&h.extra.eq(0)&h.kit.notna()].copy()
 w['tail']=w.splash.map(lambda v:len(v.split(','))-len(v.replace(',','').rstrip('0')))
 g=w.groupby('kit').agg(n=('sec','size'),pro=('sec','mean'),hits=('sw','mean'),tail=('tail','mean')).join(ai)
 g['gap']=g.new_s-g.pro
 print(k,len(w),w.match.nunique(),len(g),g.mean().round(2).to_list())
 if k=='strict':
  print(g.round(2));g.to_csv(o/'gap_focus.csv');print(w['items'].value_counts().head())
q=pd.read_csv(b/'kills20.csv');q=q[q.t.between(600,1140)]
z=q.groupby('match').agg(minutes=('t','nunique'),lane=('lane','sum'),wild=('neutral','sum'),bf=('bf','first'),nw=('nw10','first'),level=('level10','first'),quiet=('quiet','sum'))
z=z[z.minutes==10];z['farm']=(z.lane+z.wild)/10
for s in [z,z[(z.nw-4519).abs().le(500)&(z.bf-790).abs().le(60)&(z.level-7).abs().le(1)]]:
 print(len(s),s.mean().round(2).to_dict(),s.farm.median(),(s.farm<=471.9).mean())
