"""A separate blind set from other public matches, untouched by route model fitting."""
from extract import *
import time
sys.path.insert(0,str(HERE/'opponent'))
import collect_wave as source
source.pool=OUT/'extra';source.pool.mkdir(exist_ok=True)
def parse(k,url):
 raw=source.pool/f'{k}.raw'
 if not source.down(k,url):return
 d=json.loads((source.pool/f'{k}.json').read_bytes())
 dest=raw.with_suffix('.meta')
 if not dest.exists():
  result=subprocess.run([ROOT/'local/gold.exe',raw],env=dict(os.environ,GOMAXPROCS='2'),capture_output=True,timeout=150,check=True)
  match=json.loads(result.stdout)
  if int(match['id'])!=k:return
  role=[(i,x['position']) for i,x in enumerate(match['players']) if x['heroId']==1]
  if len(role)!=1 or role[0][1]!=1:return
  dest.write_text(str(role[0][0]))
 slot=int(dest.read_text())
 player=next(p for p in d['players'] if p['hero_id']==1)
 tier=(player.get('rank_tier') or 0)//10
 rec=dict(match=str(k),slot=str(slot),rank={8:'冠绝',7:'超凡',6:'万古',5:'传奇'}.get(tier,'未知或其他'),role='1',original='0')
 extract(rec);return rec
if __name__=='__main__':
 tasks={};valid=[]
 with cf.ThreadPoolExecutor(3) as ex:
  for j in range(32):
   tier=[8,7,6,8][j%4]*10
   key=9145750000-j*13211
   page=source.od('test'+str(j),f'publicMatches?min_rank={tier}&max_rank={tier+9}&less_than_match_id={key}') or []
   for x in page:
    if x['lobby_type']!=7 or x['game_mode']!=22 or x['duration']<1150 or 1 not in x['radiant_team']+x['dire_team']:continue
    k=x['match_id']
    if k in tasks or any((ROOT/'local'/fd/f'{k}.raw').exists() for fd in ['games','opp']):continue
    d=source.od(k,f'matches/{k}')
    if not d or not d.get('replay_url') or d['start_time']<1795507200 or len(d['players'])!=10 or any(p.get('leaver_status') for p in d['players']):continue
    tasks[k]=ex.submit(parse,k,d['replay_url'])
    if len(tasks)>=26:break
   if len(tasks)>=26:break
  for k,f in tasks.items():
   if f.exception():print('error',k,str(f.exception())[:120])
   elif f.result():valid.append(f.result())
 if valid:
  with open(OUT/'extra.csv','w',encoding='utf8',newline='') as out:
   w=csv.DictWriter(out,fieldnames=valid[0]);w.writeheader();w.writerows(valid)
 print('held out',len(valid))

