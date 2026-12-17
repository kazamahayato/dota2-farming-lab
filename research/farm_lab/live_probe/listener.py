"""One local movement test. Exit when position is confirmed or after 15 minutes."""
from http.server import HTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import time,math,json
from policy import Policy
policy=Policy()
LOG=Path(__file__).with_name("last_run.jsonl")
class Bridge(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def setup(self):
        super().setup()
        self.connection.settimeout(3)
    def reply(self,body):
        raw=body.encode("ascii")
        self.send_response(200)
        self.send_header("Content-Type","text/plain")
        self.send_header("Content-Length",str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)
    def do_GET(self):
        if self.path!="/health":return self.send_error(404)
        self.reply("ready")
    def do_POST(self):
        if self.path!="/farm/v1":return self.send_error(404)
        try:
            size=int(self.headers.get("Content-Length",0))
            if not 0<size<256:raise ValueError
            n,t,x,y,hp,mana,gold,sent=map(float,self.rfile.read(size).split(b","))
            if not all(math.isfinite(k) for k in [n,t,x,y,hp,mana,gold,sent]):raise ValueError
        except ValueError:return self.send_error(400)
        s=self.server
        reply="wait";meta={}
        if s.origin is None:s.origin=(x,y)
        moved=math.dist((x,y),s.origin)
        if n>=3 and hp>0 and moved<=20 and not sent and s.goal is None:
            action,meta=policy.predict(x,y,hp,mana)
            if action:
                dx,dy=action
                reply=f"move {dx} {dy}"
                s.goal=(x+dx,y+dy)
        if sent and s.goal and moved>200 and math.dist((x,y),s.goal)<45:
            reply="done";s.done=True
        row=dict(seq=n,game_time=t,x=x,y=y,hp=hp,mana=mana,gold=gold,applied=sent,moved=round(moved,2),reply=reply,policy=meta,remaining=round(math.dist((x,y),s.goal),2) if s.goal else None)
        with LOG.open("a",encoding="utf8") as f:f.write(json.dumps(row)+"\n")
        self.reply(reply)
if __name__=="__main__":
    with HTTPServer(("127.0.0.1",18765),Bridge) as s:
        s.done=False;s.goal=s.origin=None;s.timeout=1
        end=time.monotonic()+900
        if LOG.exists() and LOG.stat().st_size: LOG.rename(LOG.with_name("run_"+str(time.time_ns())+".jsonl"))
        print("Ready",flush=True)
        while time.monotonic()<end and not s.done:s.handle_request()
        print("Confirmed" if s.done else "Timed out",flush=True)
