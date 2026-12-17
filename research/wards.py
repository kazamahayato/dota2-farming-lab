from markers import *
with (R/'wards.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('match slot ally type x y start end observed_end deward_est radius_units'.split())
 for g in read('pilot/matches.csv'):
  k=g['match'];m=json.loads((D/f'{k}.json').read_bytes())
  for s,p in enumerate(m['players']):
   for e in p['stats'].get('wards') or []:
    w.writerow([k,s,int(s//5==int(g['slot'])//5),['observer','sentry'][e['type']],e.get('positionX',''),e.get('positionY',''),e['time'],e.get('endTime',m['durationSeconds']),int('endTime' in e),int(e.get('killed',False)),[1600,1050][e['type']]])
a=list(read(R/'wards.csv'));print(len(a),sum(not r['x'] or not r['y'] for r in a))
