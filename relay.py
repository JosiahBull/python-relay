"""Internal Alertmanager receiver. No credentials, external network or host access."""
import json, os, time, uuid
from socketserver import TCPServer
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
out = Path('/outbox')
class Receiver(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        self.send_error(404) if self.path != '/health' else self.reply()
    def reply(self):
        self.send_response(200)
        self.end_headers()
    def do_POST(self):
        self.connection.settimeout(4)
        try:
            size=int(self.headers.get('Content-Length',0))
            assert 0<size<=512*1024 and self.path in ['/mail','/both','/chat','/heartbeat']
            obj=json.loads(self.rfile.read(size))
            assert obj['receiver']==self.path[1:] and obj['alerts']
            pulse=self.path=='/heartbeat'
            if pulse:
                assert obj['status']=='firing' and len(obj['alerts'])==1
                a=obj['alerts'][0]
                assert a['labels']['alertname']=='OakWatchdog' and a['labels']['site']=='oak'
            msg={'route':self.path[1:], 'at':time.time(), 'alerts':[
                 [a['status'],*[a['labels'].get(k,'') for k in ('alertname','severity','service','resource')],
                  a.get('annotations',{}).get('summary','')] for a in obj['alerts'][:50]]}
            assert all(isinstance(v,str) and len(v)<500 for row in msg['alerts'] for v in row)
            if not pulse and len(list(out.glob('*.json')))>=400: return self.send_error(503)
            key='pulse' if pulse else uuid.uuid4().hex
            temp=out/(key+'.tmp')
            temp.write_text(json.dumps(msg))
            os.replace(temp,out/(key+'.json'))
        except Exception:
            return self.send_error(400)
        self.reply()
os.umask(0o077)
class LocalServer(HTTPServer):
    def server_bind(self):
        # HTTPServer's reverse lookup can block startup on a network with no DNS.
        TCPServer.server_bind(self)
        self.server_name = 'relay'
        self.server_port = self.server_address[1]

LocalServer(('0.0.0.0',8080),Receiver).serve_forever()
