from spread import *
from collections import Counter
for r in games:
 k=r['match'];s=r['slot'];p=Path('local/waves/'+k+'.txt')
 if not p.exists():continue
 v=[x.split() for x in p.read_text().splitlines()]
 n=[x for x in v if x[0]=='N' and x[2]==s];w=[x for x in v if x[0]=='W' and x[2]==s]
 gold=[e for e in rows(f'local/games/{k}.csv') if e['slot']==s and e['reason']=='14']
 print(k,len(n),len(w),len(gold),sum(int(e['gold']) for e in gold),sum(int(e[8]) for e in w),[x[3] for x in w if abs(float(x[3])-round(float(x[3])/60)*60)>1][:4],(Counter(x[3] for x in n)-Counter(x[-1] for x in w)).most_common(4))
