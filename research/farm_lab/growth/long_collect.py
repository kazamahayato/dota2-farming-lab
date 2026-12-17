from long_data import *
import sys,os,subprocess,concurrent.futures as cf
sys.path.insert(0,'../opponent')
import collect_wave as cw
pool=cache/'extra'
pool.mkdir(exist_ok=True)
cw.pool=pool
def work(m,slot,url):
 if not cw.down(m,url):return
 path=cache/(m+'.lite')
 if not path.exists():
  with path.with_suffix('.tmp').open('wb') as f:
   subprocess.run([cache/'pair.exe',pool/(m+'.raw')],env=dict(os.environ,LAB_SLOT=str(slot),LIGHT='1',GOMAXPROCS='2'),check=True,stdout=f,stderr=subprocess.DEVNULL)
  path.with_suffix('.tmp').replace(path)
 a=data(m);ts=towers(a)
 if not any(pd.isna(ts)):print('both',m,max(ts),flush=True)
def collect():
 todo=[]
 with cf.ThreadPoolExecutor(3) as ex:
  for j in range(54):
   r=5 if j%4!=3 else 8
   key=9149950000-j*24301
   page=cw.od('list'+str(key),f'publicMatches?min_rank={r}0&max_rank={r}9&less_than_match_id={key}')
   for x in page or []:
    if not(x['lobby_type']==7 and x['game_mode']==22 and x['duration']>=1260 and 1 in x['dire_team']):continue
    m=str(x['match_id'])
    g=cw.od(m,'matches/'+m)
    if not g or not g.get('replay_url') or any(p.get('leaver_status') for p in g['players']):continue
    user=next((p for p in g['players'][5:] if p['hero_id']==1),None)
    if not user or (user.get('rank_tier') or 0)//10 not in [5,8] or user.get('lane_role') not in [None,1]:continue
    if any(g.get('tower_status_'+side,0)&1 for side in ['radiant','dire']):continue
    print('candidate',m,user['rank_tier'],flush=True)
    todo.append(ex.submit(work,m,g['players'].index(user),g['replay_url']))
    if len(todo)>=22:break
   if len(todo)>=22:break
 for f in todo:
  if f.exception():print(f.exception())
if __name__=='__main__':collect()

