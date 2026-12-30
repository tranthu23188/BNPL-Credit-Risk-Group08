"""Chạy cục bộ, không cần cài thư viện bên ngoài."""
import json,webbrowser,sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from bnpl import ROOT,load,batch,reconcile

class Demo(BaseHTTPRequestHandler):
    def send(self,data,kind='application/json',code=200):
        b=data if isinstance(data,bytes) else json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Length',str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.path=='/':
            return self.send((ROOT/'index.html').read_bytes(),'text/html')
        if self.path=='/sample':
            return self.send(load())
        if self.path in ('/plan/2026-03-31','/plan/2026-04-02'):
            data=json.loads((ROOT/'lich_tra.json').read_text(encoding='utf-8'))
            return self.send({k:reconcile(v,self.path[-10:]) for k,v in data.items()})
        self.send_error(404)
    def do_POST(self):
        try:
            size=int(self.headers.get('Content-Length','0'))
            if self.path!='/evaluate' or not 0<size<1000000:
                raise ValueError
            rows=json.loads(self.rfile.read(size))
            if not isinstance(rows,list) or len(rows)>1000 or not all(isinstance(r,dict) for r in rows):
                raise ValueError
            self.send(batch(rows))
        except (TypeError,ValueError):
            self.send({'error':'Vui lòng kiểm tra lại dữ liệu.'},code=400)

if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',8765),Demo) as server:
        url='http://127.0.0.1:8765/'
        print(url,'• Ctrl+C để dừng')
        if '--quiet' not in sys.argv:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
