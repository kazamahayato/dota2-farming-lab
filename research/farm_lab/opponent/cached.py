from collect_wave import *
def cached():
 with cf.ThreadPoolExecutor(3) as ex:
  for f in base.glob("91*.json"):
   d=json.loads(f.read_bytes())
   if not d.get("replay_url") or d.get("game_mode")!=22 or d.get("lobby_type")!=7 or d["duration"]<1050 or d["start_time"]<1795507200: continue
   if not any(p["hero_id"]==1 for p in d["players"]) or any(p.get("leaver_status") for p in d["players"]):continue
   raw=base/'games'/(f.stem+'.raw')
   if raw.exists():continue
   (pool/f.name).write_bytes(f.read_bytes())
   ex.submit(down,int(f.stem),d["replay_url"])
if __name__=="__main__":cached()

