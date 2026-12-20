from serveur import Serveur,ThreadingHTTPServer
from rag import *
import threading,sys,webbrowser
from intelligence import statut
lock=threading.Lock()
docs=corpus()
class API(Serveur):
    def do_GET(self):
        routes={'/':('studio.html','text/html'),'/studio.js':('studio.js','text/javascript'),'/studio.css':('studio.css','text/css')}
        if self.path in routes:
            f,m=routes[self.path]
            return self.envoyer((ROOT/'web'/f).read_bytes(),mime=m)
        if self.path=='/tp9':self.path='/'
        return super().do_GET()
    def do_POST(self):
        if self.path!='/rag':return super().do_POST()
        try:
            if self.headers.get('Origin') not in (None,'http://127.0.0.1:8100','http://localhost:8100') or self.headers.get_content_type()!='application/json':raise ValueError
            n=int(self.headers['Content-Length'])
            if not 0<n<16000000:raise ValueError
            b=json.loads(self.rfile.read(n))
            key=self.headers['X-Session']
            if not re.fullmatch('[0-9a-f-]{36}',key):raise ValueError
            u=hashlib.sha256(key.encode()).hexdigest()
            with lock:
                a=Atelier(ROOT/'memoire.sqlite',docs.copy())
                try:
                    op=b['op'];r={}
                    if op=='ask':r=a.ask(u,b['q'],b['mode'],b['day'],b['ia'],scope=b['scope'])
                    if op=='save':a.save(u,b['text'],b['source'],b.get('mid'))
                    if op=='feedback':r=a.feedback(u,b['rid'],b['text'],b.get('mid'))
                    if op=='upload':r={'count':a.upload(u,b['name'],base64.b64decode(b['data'],validate=True))}
                    result=dict(result=r,memory=a.history(u,True),graph=a.graph,ia=statut(),imports=sorted(set(d['ref'].split(' · ')[0] for d in a.docs if d['owner']==u)),tests=json.loads((ROOT/'validation.json').read_text(encoding='utf8')))
                finally:a.db.close()
            self.envoyer(result)
        except sqlite3.IntegrityError:self.envoyer({'error':'Ce fichier existe déjà. Renommez la nouvelle version.'},400)
        except Exception as e:self.envoyer({'error':'Vérifiez la demande ou le fichier. '+type(e).__name__},400)
if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',8100),API) as s:
        print('http://127.0.0.1:8100',flush=True)
        if '--ouvrir' in sys.argv:webbrowser.open('http://127.0.0.1:8100')
        s.serve_forever()

