from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
import time
dest=Path(__file__).with_name('two01.csv')
class Handler(BaseHTTPRequestHandler):
 def do_POST(self):
  n=int(self.headers.get('Content-Length',0))
  if self.path!='/step2' or not 0<n<100000:return self.send_error(400)
  s=self.rfile.read(n).decode('ascii')
  if s.startswith('A,1,') and (not dest.exists() or s.count('\n')>=dest.read_text().count('\n')):
   dest.write_text(s)
   if '\nZ,' in s:self.server.finished=True
  self.send_response(200);self.end_headers();self.wfile.write(b'ok')
with HTTPServer(('127.0.0.1',18769),Handler) as srv:
 srv.timeout=2;srv.finished=False;end=time.time()+360
 while not srv.finished and time.time()<end:srv.handle_request()
