from queue_games import *
def more():
 for j in range(11,45):
  a=options();selected=[]
  for i in range(5,9):
   for h in H:
    ks=[k for k in a[i,h] if not file(k,'fail').exists() and (not file(k,'json').exists() or role(k,h)==1)]
    have=sum(file(k,'json').exists() for k in ks)
    if have>=3:continue
    if len(ks)>=5: continue
    selected.append((len(ks),i,h))
  print('need',selected)
  if not selected:break
  for n,i,h in sorted(selected):
   keys=[k for k,x in pubs(i).items() if h in x['radiant_team']+x['dire_team'] and not (L/f'{k}.json').exists()]
   if len(keys)<3:
    grab((f'pub{i}_{j}',f'publicMatches?min_rank={i*10}&max_rank={i*10+9}&less_than_match_id={9143800000-j*19000}'));time.sleep(1.4)
   for k in keys[:3]:
    result=grab((k,f'matches/{k}'))
    time.sleep(1.35 if result else 12)
if __name__=='__main__':more()
