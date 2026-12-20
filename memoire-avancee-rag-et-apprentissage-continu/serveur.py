"""TP9 · API React et agent Document A2A sur la boucle locale."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json,re,os,threading,sys
from services import ROOT,a2a_reponse,uid
from cartes import carte,ROLES
from equipe import SCENARIOS,lancer,Session,ConversationBufferMemory
from intelligence import statut
from agent import catalogue_public

class Serveur(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def envoyer(self,data,code=200,mime="application/json"):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type",mime+("; charset=utf-8" if mime!="image/png" else ""))
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        port=self.server.server_port
        if self.path=="/api/config":
            return self.envoyer(dict(agents=[carte(k,port) for k in ROLES],scenarios=SCENARIOS,ia=statut(),outils=catalogue_public()))
        if self.path=="/.well-known/agent-card.json":return self.envoyer(carte("document",port))
        if self.path.startswith("/cards/") and self.path.split("/")[-1] in ROLES:
            return self.envoyer(carte(self.path.split("/")[-1],port))
        fichiers={"/":("web/index.html","text/html"),"/style.css":("web/style.css","text/css"),"/app.js":("web/app.js","text/javascript"),
          "/simulation.png":("ressources/simulation.png","image/png"),"/preuves":("preuves/tests.json","application/json")}
        if self.path in fichiers:
            path,mime=fichiers[self.path]
            if (ROOT/path).is_file():return self.envoyer((ROOT/path).read_bytes(),mime=mime)
        self.envoyer({"erreur":"Ressource inconnue"},404)
    def do_POST(self):
        try:
            port=self.server.server_port
            if self.headers.get("Origin") not in (None,f"http://127.0.0.1:{port}",f"http://localhost:{port}"):
                return self.envoyer({},403)
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=30000000 or self.headers.get_content_type()!="application/json":raise ValueError
            body=json.loads(self.rfile.read(size))
            if self.path=="/a2a":return self.envoyer(a2a_reponse(body))
            if self.path!="/api/run":return self.envoyer({},404)
            question=body["question"].strip()
            if not 0<len(question)<=1500:raise ValueError
            session=body.get("session","")
            if not re.fullmatch(r"[a-zA-Z0-9-]{15,64}",session):session=uid()
            dossier=ROOT/"sessions";dossier.mkdir(exist_ok=True)
            path=dossier/(session+".json")
            precedent=json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
            memo=Session(precedent.get("memoire",{}))
            for k in ("groupe","projet"):
                if body.get(k):memo.retenir(k,body[k])
            # Mémoire TP6 limitée au dernier échange utile, distincte du dossier partagé.
            buffer=ConversationBufferMemory(memory_key="historique",input_key="input",output_key="output",human_prefix="Élève",ai_prefix="Agent")
            if precedent:
                buffer.save_context({"input":"Dernière analyse"},{"output":precedent["resume"]})
            if re.search(r"rappelle|précédent|reprendre le bilan",question.lower()) and precedent:
                return self.envoyer(dict(session=session,rappel=buffer.load_memory_variables({})["historique"],memoire=memo.resume()))
            r=lancer(question,port=port,ia=bool(body.get("ia")),scan=body.get("scan"),fichiers=body.get("fichiers",[])[:5],
                panne=body.get("panne"),resume=memo.resume())
            r["session"]=session
            v=r["donnees"]["validation"]
            synthese=" · ".join([str(memo.resume()),str(r["donnees"].get("planning",{}).get("volumes",{})),v["decision"],*v["alertes"][:2]])
            temp=dossier/(uid()+".tmp")
            temp.write_text(json.dumps(dict(memoire=memo.resume(),resume=synthese,contexte=r["contexte"]),ensure_ascii=False),encoding="utf8")
            temp.replace(path)
            self.envoyer(r)
        except (ValueError,KeyError,AttributeError,TypeError,IndexError):
            self.envoyer({"erreur":"Vérifiez la demande, les fichiers et leur taille (20 Mo cumulés)."},400)
        except Exception as e:
            self.envoyer({"erreur":"Traitement interrompu · "+type(e).__name__},500)

def ouvrir(port=8099):return ThreadingHTTPServer(("127.0.0.1",port),Serveur)
if __name__=="__main__":
    import webbrowser
    with ouvrir() as server:
        print("Forma · http://127.0.0.1:8099",flush=True)
        if "--ouvrir" in sys.argv:webbrowser.open("http://127.0.0.1:8099")
        try:server.serve_forever()
        except KeyboardInterrupt:pass
