import csv, json, sys, math
from pathlib import Path

def write(folder,name,rows):
    if not rows:
        raise ValueError(f"No rows in {name}")
    with (folder/(name+".csv")).open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def positions(data):
    track={}
    for r in data["positionTrack"]:
        assert len(r["p"])==20
        track[r["t"]]=[tuple(r["p"][i:i+2]) if min(r["p"][i:i+2])>=0 else None for i in range(0,20,2)]
    return track

def pvp(data):
    return [e for e in data["damageSeconds"] if 0<=e["a"]<10 and 0<=e["v"]<10
            and e["a"]//5!=e["v"]//5 and e["d"]>0 and not e.get("u")]

def travel(track,i,start,end):
    pts=[track[t][i] for t in range(start,end+1)]
    if None in pts:
        return None
    return round(sum(math.dist(a,b) for a,b in zip(pts,pts[1:])),2)

def run(data,od=None):
    out=Path("results")/str(int(data["id"]))
    out.mkdir(parents=True,exist_ok=True)
    players=data["players"]
    end=data["durationSeconds"]
    track=positions(data)
    assert len(players)==10 and all(p["isRadiant"]==(i<5) for i,p in enumerate(players))
    assert set(track)==set(range(end+1))
    if od:
        assert int(data["id"])==od["match_id"] and abs(end-od["duration"])<=2
        assert [(p["heroId"],p["numLastHits"]) for p in players]==[(p["hero_id"],p["last_hits"]) for p in od["players"]]
    damage=pvp(data)
    write(out,"damage",[{k:e[k] for k in ("t","a","v","d","k")} for e in damage])
    states=[]
    minutes=[]
    for i,p in enumerate(players):
        s=p["stats"]
        for t,pts in track.items():
            x,y=pts[i] or (None,None)
            states.append(dict(t=t,slot=i,hero=p["heroName"],x=x,y=y,**{k:v[t] for k,v in s["vitals"].items()}))
        for minute in range(10,min(30,end//60)):
            t=minute*60
            lh=s["lastHitsPerMinute"]
            minutes.append(dict(minute=minute,slot=i,hero=p["heroName"],position_est=p["position"],
                last_hits_delta=lh[minute+1]-lh[minute],path_cells=travel(track,i,t,t+60),
                damage_contact_seconds=len({e["t"] for e in damage if t<=e["t"]<t+60 and i in (e["a"],e["v"])})))
    write(out,"states",states)
    write(out,"minutes",minutes)
    waves=[]
    for r in data["laneWaveTrack"]:
        for j in range(6):
            x,y,n=r["w"][3*j:3*j+3]
            waves.append(dict(t=r["t"],lane=["top","mid","bot"][j//2],side=["radiant","dire"][j%2],x=x,y=y,count=n))
    write(out,"waves",waves)
    windows=[("parser",int(f["startTime"]),math.ceil(f["endTime"])) for f in data["teamfights"]]
    if od:
        windows.extend(("OpenDota",f["start"],f["end"]) for f in od["teamfights"])
    rows=[]
    for source,a,b in windows:
        if not 600<=a<1800:
            continue
        hits=[e for e in damage if a<=e["t"]<b]
        for i,p in enumerate(players):
            own=[e for e in hits if i in (e["a"],e["v"])]
            rows.append(dict(source=source,start=a,end=b,slot=i,hero=p["heroName"],position_est=p["position"],
                pre30_path_cells=travel(track,i,a-30,a),first_contact_s=min((e["t"]-a for e in own),default=None),
                dealt=sum(e["d"] for e in own if e["a"]==i),taken=sum(e["d"] for e in own if e["v"]==i)))
    if rows:
        write(out,"windows",rows)
    print(out,len(states),len(minutes),len(damage),len(rows),len(waves))

if __name__=="__main__":
    run(*[json.loads(Path(p).read_bytes()) for p in sys.argv[1:]])
