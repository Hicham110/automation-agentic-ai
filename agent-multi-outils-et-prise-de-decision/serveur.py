"""Serveur local sans dépendances externes."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from agent import agent, donnees
from documents import extraire
from intelligence import agent_ia, statut

WEB = Path(__file__).resolve().parent / "web"
FICHIERS = {"/":("index.html","text/html"),"/app.js":("app.js","text/javascript"),
            "/style.css":("style.css","text/css")}

class Serveur(BaseHTTPRequestHandler):
    def envoyer(self, contenu, mime="application/json", code=200):
        if not isinstance(contenu,bytes):
            contenu = json.dumps(contenu,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(code)
        self.send_header("Content-Type",mime+"; charset=utf-8")
        self.send_header("Content-Length",str(len(contenu)))
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(contenu)

    def do_GET(self):
        if self.path=="/api/master":
            self.envoyer({**donnees(),'ia':statut()})
        elif self.path in FICHIERS:
            nom,mime=FICHIERS[self.path]
            self.envoyer((WEB/nom).read_bytes(),mime)
        else:
            self.send_error(404)

    def do_POST(self):
        try:
            taille=int(self.headers.get("Content-Length","0"))
            if self.path.startswith("/api/import/") and self.headers.get_content_type()=="application/octet-stream":
                if not 0 < taille <= 20*1024*1024:
                    self.envoyer({"erreur":"Fichier vide ou supérieur à 20 Mo."},code=400)
                    return
                try:
                    blocs=extraire(self.rfile.read(taille),self.path.split("/")[-1])
                except ValueError as e:
                    self.envoyer({"erreur":str(e)},code=400)
                except Exception:
                    self.envoyer({"erreur":"Fichier illisible. Vérifiez le format et la protection du document."},code=400)
                else:
                    self.envoyer({"blocs":blocs})
                return
            if self.path!="/api/agent" or not 0<taille<=100000 or self.headers.get_content_type()!="application/json":
                raise ValueError
            payload=json.loads(self.rfile.read(taille))
            q=payload["question"]
            sources=payload.get("sources")
            if sources is not None and (not isinstance(sources,list) or len(sources)>10 or not all(
                isinstance(s,dict) and set(s)=={"nom","source","texte"} and all(isinstance(v,str) and len(v)<=1000 for v in s.values()) for s in sources)):
                raise ValueError
            if not isinstance(q,str) or not 0<len(q.strip())<=500:
                raise ValueError
        except (KeyError,TypeError,ValueError):
            self.envoyer({"erreur":"Question invalide"},code=400)
            return
        self.envoyer(agent_ia(q,sources))

if __name__=="__main__":
    import argparse, webbrowser
    parser=argparse.ArgumentParser()
    parser.add_argument("--ouvrir",action="store_true")
    parser.add_argument("--port",type=int,default=8088)
    args=parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",args.port),Serveur) as serveur:
        url=f"http://127.0.0.1:{serveur.server_port}"
        print("TP8 disponible sur",url,flush=True)
        if args.ouvrir:
            webbrowser.open(url)
        try:
            serveur.serve_forever()
        except KeyboardInterrupt:
            pass
