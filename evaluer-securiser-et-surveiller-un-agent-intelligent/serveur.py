from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from audit import ROOT,QUESTIONS,DOC,audit
import json,sys,webbrowser,threading
lock=threading.Lock()
class API(BaseHTTPRequestHandler):
    def send(self,data,code=200,mime='application/json'):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path=='/tests':return self.send(dict(questions=QUESTIONS,doc=DOC,results=json.loads((ROOT/'preuves/audit.json').read_text('utf8'))))
        routes={'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/style.css':('style.css','text/css')}
        if self.path not in routes:return self.send({},404)
        f,m=routes[self.path];self.send((ROOT/'web'/f).read_bytes(),mime=m)
    def do_POST(self):
        if self.path!='/audit' or self.headers.get('Origin') not in (None,'http://127.0.0.1:8111','http://localhost:8111'):return self.send({},403)
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<=60000 or self.headers.get_content_type()!='application/json':raise ValueError
            b=json.loads(self.rfile.read(size))
            if b['role'] not in ['lecteur-demo','invite-demo'] or type(b['panne'])!=bool:raise ValueError
            r=audit(b['q'],b['doc'],b['panne'],b['role'],b['decision'])
            with lock:
                with (ROOT/'preuves/journal.jsonl').open('a',encoding='utf8') as f:
                    f.write(json.dumps({k:r[k] for k in ['date','task_id','identite','status','appels','duree_s','trace','approbation']},ensure_ascii=False)+'\n')
            self.send(r)
        except (ValueError,KeyError,TypeError):self.send({'error':'Vérifiez la saisie et la taille du texte.'},400)
if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',8111),API) as srv:
        print('http://127.0.0.1:8111',flush=True)
        if '--ouvrir' in sys.argv:webbrowser.open('http://127.0.0.1:8111')
        srv.serve_forever()
