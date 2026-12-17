import requests,json,time,concurrent.futures as cf
from pathlib import Path
L=Path("local")
def get(n,q):
 p=L/(str(n)+".json")
 if not p.exists():
  r=requests.get("https://api.opendota.com/api/"+q,timeout=25)
  if r.status_code!=200: print(n,r.status_code,r.text[:100]);return []
  p.write_bytes(r.content)
 return json.loads(p.read_bytes())
def page(i):
 q="proMatches" if i==0 else f"publicMatches?min_rank={i*10}&max_rank={i*10+9}&less_than_match_id=9143800000"
 m=get(f"old{i}",q)
 a=[x for x in m if i==0 or x["lobby_type"]==7 and x['duration']>=1500]
 if a:
  x=a[0];k=x['match_id'];d=get(k,f"matches/{k}")
  if d:print(i,len(a),k,d.get("version"),d.get("replay_url"),[(p["hero_id"],p.get("rank_tier"),p.get("lane_role")) for p in d["players"]])
if __name__=="__main__":list(cf.ThreadPoolExecutor(5).map(page,[0,5,6,7,8]))

