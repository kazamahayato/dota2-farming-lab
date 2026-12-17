from spread import *
import pandas as pd,itertools,math
from collections import Counter,defaultdict
Q=Path('pilot/cycles');Q.mkdir(exist_ok=True)
def save(df,name):
 df.to_csv(Q/(name+'.csv'),index=False,float_format='%.4f',encoding='utf-8-sig')
def clock(t):return f'{int(t//60):02d}:{t%60:06.3f}'
def game(r):
 k=r['match'];s=int(r['slot'])
 path=Path('local/waves',k+'.txt')
 if not path.exists():return [],[],[]
 duration=json.load(open(f'local/games/{k}.json','rb'))['durationSeconds']
 log=[x.split() for x in path.read_text().splitlines()]
 w=[x for x in log if x[0]=='W']
 mud=defaultdict(list)
 for x in w:
  if x[-1]=='mud_golem':mud[tuple(x[4:6])].append((float(x[1]),float(x[3])))
 ev=[];base=dict(match=k,hero=r['hero'],group=r['group'])
 def add(t,kind,unit,camp='',spawn=None,method=''):
  if 0<=t<duration:
   ev.append(dict(**base,t=t,time=clock(t),phase=round(t%60,4),kind=kind,unit=unit,camp=camp,spawn=spawn,method=method))
 for line in Path('local/deaths',k+'.txt').read_text().splitlines():
  x=line.split()
  if x[0]=='K' and int(x[2])==s and ('goodguys' in x[3])==(s>=5):add(float(x[1]),'L',x[3])
 missing=Counter((x[1],x[2]) for x in log if x[0]=='N' and int(x[2])==s)
 for x in w:
  if int(x[2])!=s:continue
  missing[x[1],x[2]]-=1
  wake=float(x[3]);pt=tuple(x[4:6]);method='entity'
  if x[-1]=='mud_golem_split':
   choices=[(abs(t-wake),u) for t,u in mud[pt] if abs(t-wake)<.35]
   wake=min(choices)[1] if choices else -1;method='parent' if choices else 'unknown'
  spawn=round(wake/60)*60 if wake>58 and abs(wake-round(wake/60)*60)<1 else None
  add(float(x[1]),'J',x[-1],':'.join(pt),spawn,method)
 for (t,_),count in missing.items():
  assert count>=0
  for _ in range(count):add(float(t),'J','unknown','',None,'unmatched')
 ev.sort(key=lambda a:a['t'])
 gold=defaultdict(int)
 for v in rows(f'local/games/{k}.csv'):
  if int(v['slot'])==s and int(v['reason']) in (13,14) and int(v['gold'])>0:
   gold[round(float(v['t'])*1000),int(v['reason'])]+=int(v['gold'])
 both={t for t,g in itertools.groupby(ev,key=lambda a:a['t']) if len(set(a['kind'] for a in g))>1}
 for v in ev:v['tie']=int(v['t'] in both)
 runs=[list(e) for _,e in itertools.groupby(ev,key=lambda a:a['kind'])]
 result=[];waves=[]
 for j,run in enumerate(runs):
  for v in run:v['run']=j
  if j==0 or j+1==len(runs) or run[0]['kind']!='J':continue
  left,right=runs[j-1],runs[j+1]
  t0,t1,t2,t3=left[-1]['t'],run[0]['t'],run[-1]['t'],right[0]['t']
  key=f'{k}-{j}'
  for v in run:v['cycle']=key
  wave=defaultdict(list);un=0
  for v in run:
   if v['spawn'] is None:un+=1
   else:wave[v['camp'],v['spawn']].append(v)
  for (camp,spawn),vs in wave.items():
   waves.append(dict(**base,cycle=key,camp=camp,spawn=spawn,spawn_time=clock(spawn),first=vs[0]['t'],last=vs[-1]['t'],kills=len(vs)))
  def money(vs,code):return sum(gold[t+offset,code] for t in {round(x["t"]*1000) for x in vs} for offset in (-1,0,1))
  if un==0:
   official=sum(int(x[8]) for x in w if int(x[2])==s and t1<=float(x[1])<=t2)
   assert official==money(run,14),(k,t1,official,money(run,14))
  mark=any(x['tie'] for x in [left[-1],right[0]]+run)
  result.append(dict(**base,cycle=key,left_run=j-1,right_run=j+1,pre=len(left),post=len(right),neutral_kills=len(run),waves=len(wave),camps=len({c for c,p in wave}),unmapped=un,tie=int(mark),j_gold=money(run,14),pre_gold=money(left,13),post_gold=money(right,13),pre_first=left[0]['t'],pre_last=t0,j_first=t1,j_last=t2,post_first=t3,post_last=right[-1]['t'],gap=t3-t0,to_j=t1-t0,in_j=t2-t1,back=t3-t2,pre_phase=t0%60,j_phase=t1%60,post_phase=t3%60,cross=int(t3//60>t0//60),fresh=sum(t0<p<=t3 for c,p in wave),pre_times=' | '.join(x['time'] for x in left),j_times=' | '.join(x['time'] for x in run),post_times=' | '.join(x['time'] for x in right),wave_ids=' | '.join(c+'@'+clock(p) for c,p in wave)))
 return ev,result,waves
if __name__=='__main__':
 batches=[game(r) for r in games]
 e,a,w=[pd.DataFrame(sum(b,[])) for b in zip(*batches)]
 print('games events cycles waves',e.match.nunique(),e.kind.value_counts().to_dict(),len(a),len(w))
 print('missing, tie',a.unmapped.sum(),a.tie.sum(),e[e.kind=='J'].method.value_counts())
 print(a.groupby('group')[['pre','post','waves','j_gold','gap']].mean().round(1))
 if e.match.nunique()==45:
  save(e,'events');save(a,'cycles');save(w,'waves')
