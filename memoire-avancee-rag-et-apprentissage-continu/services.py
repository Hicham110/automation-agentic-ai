"""Services en lecture seule : documents, A2A, OCR et comparaison des créneaux."""
import json,re,io,base64,threading
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4
from urllib.request import Request,urlopen
from functools import lru_cache
from agent import courses,jours,normaliser
from assistant_ia import rechercher, verifier, mots
from documents import extraire
from cartes import carte

ROOT=Path(__file__).resolve().parent
def uid(): return str(uuid4())
def now(): return datetime.now(timezone.utc).isoformat(timespec="milliseconds")
def image_data(scan):
    if not scan:
        return (ROOT/"ressources/simulation.png").read_bytes()
    return base64.b64decode(scan["data"],validate=True)

def identifier(s):
    text=normaliser(s).replace(" ","")
    for c in courses:
        if normaliser(c).replace(" ","") in text: return c
    if "alagentic" in text: return "AI Agentic"

def ligne(s,score=1):
    nom=identifier(s)
    jour=next((v for k,v in jours.items() if k.lower() in normaliser(s) or v in normaliser(s)),None)
    hh=re.findall(r"(?<!\d)([01]?\d|2[0-3])\s*[:hH]\s*([0-5]\d)(?!\d)",s)
    if not hh:
        hh=re.findall(r"(?<!\d)([01]?\d|2[0-3])\s*[hH]\b()",s)
    times=[f"{int(h):02}:{m or '00'}" for h,m in hh]
    valid=score>=.82 and len(times)==2 and times[0]<times[1]
    return dict(course=nom,day=jour if score>=.82 else None,start=times[0] if valid else None,
                end=times[1] if valid else None,confidence=round(score,3),raw=s,
                incertain=not(valid and nom and jour) or "alagentic" in normaliser(s).replace(" ",""))

lock=threading.Lock()
@lru_cache(maxsize=1)
def moteur():
    from rapidocr_onnxruntime import RapidOCR
    return RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1)

def ocr(scan):
    import numpy as np
    from PIL import Image
    data=image_data(scan)
    titre=scan["name"] if scan else "simulation.png · EXEMPLE FICTIF, annexe A absente"
    with lock:
        if data.startswith(b"%PDF"):
            import pypdfium2
            doc=pypdfium2.PdfDocument(data)
            num=int(scan.get("page",1))
            if not 1<=num<=len(doc):raise ValueError("Page PDF inexistante.")
            pg=doc[num-1]
            img=pg.render(scale=min(2.4,2400/max(pg.get_size()))).to_pil().copy()
            titre+=f" · page {num}"
        else:
            img=Image.open(io.BytesIO(data))
        if img.width*img.height>25000000: raise ValueError("Image trop grande.")
        boxes,_=moteur()(np.asarray(img.convert("RGB"))[:,:,::-1].copy())
    if not boxes: raise ValueError("Image illisible. Demander un meilleur scan.")
    groups=[]
    for box,t,c in sorted(boxes,key=lambda b:sum(pt[1] for pt in b[0])/4):
        y=sum(pt[1] for pt in box)/4
        if not groups or abs(groups[-1][0]-y)>max(6,abs(box[2][1]-box[0][1])*.65):
            groups.append((y,[]))
        groups[-1][1].append((box[0][0],t,float(c)))
    raw=[]; rows=[]
    for _,g in groups:
        txt=" ".join(b[1] for b in sorted(g))
        raw.append(txt)
        if identifier(txt) or re.search(r"\d[:hH]\d",txt):
            rows.append(ligne(txt,min(b[2] for b in g)))
    for c in courses:
        if not any(x["course"]==c for x in rows):
            rows.append(dict(ligne(""),course=c,incertain=True))
    return dict(source=titre,raw="\n".join(raw),rows=rows,statut="provisoire non validé",simulation=not scan)

@lru_cache(maxsize=1)
def support():
    from pypdf import PdfReader
    return " ".join(PdfReader(ROOT/"ressources/Enonce_TP8.pdf").pages[0].extract_text().split())

def document(params):
    q=params["question"]
    docs=[]; rows=[]
    texte=support()
    etat,choix=verifier(rechercher(q))
    for d in choix:
        docs.append(dict(source=d["source"],version=d["version"],texte=d["passage"]))
    if params["planning"]:
        for c in courses:
            for passage in re.findall(r"\{[^{}]*"+re.escape(c)+r"[^{}]*\}",texte):
                src="Énoncé TP8 · p. 1"
                docs.append(dict(source=src,version=1,texte=passage))
                vals=re.findall(r'"(?:day|start|end)"\s*:\s*"?([A-Za-z0-9]+)',passage)
                if len(vals)==3:
                    d,a,b=vals
                    rows.append(dict(ligne(f"{c} {d} {a}:00 {b}:00"),source=src))
    for bloc in params.get("extraits",[]):
        docs.append(dict(source=bloc["source"],version="import",texte=bloc["texte"]))
        for part in re.split(r"(?<=\d{2}:\d{2})\s+(?=AI Agentic|Machine Learning|Deep Learning)",bloc["texte"]):
            if identifier(part) and re.search(r"\d[:hH]\d",part):
                rows.append(dict(ligne(part),source=bloc["source"]))
    return {"passages":docs,"rows":rows,"etat":etat if choix else ("documenté" if docs else "absent")}

def a2a_reponse(req):
    msg=req["params"]["message"]
    if req["method"]!="message/send":raise ValueError("Méthode inconnue")
    resultat=document(msg["parts"][0]["data"])
    task={"id":uid(),"contextId":msg["contextId"],"kind":"task",
          "status":{"state":"completed","timestamp":now()},
          "artifacts":[{"artifactId":uid(),"name":"preuves_documentaires","parts":[{"kind":"data","data":resultat}]}]}
    return {"jsonrpc":"2.0","id":req["id"],"result":task}

def distant(port,ctx,payload):
    base=f"http://127.0.0.1:{port}"
    with urlopen(base+"/.well-known/agent-card.json",timeout=8) as r:
        card=json.load(r)
    if card["url"]!=base+"/a2a" or card["skills"][0]["id"]!="document":
        raise ValueError("Destinataire A2A invalide")
    rpc={"jsonrpc":"2.0","id":uid(),"method":"message/send","params":{"message":{
        "kind":"message","messageId":uid(),"contextId":ctx,"role":"user","parts":[{"kind":"data","data":payload}]}}}
    with urlopen(Request(card["url"],data=json.dumps(rpc).encode(),headers={"Content-Type":"application/json"}),timeout=20) as r:
        res=json.load(r)
    if res["id"]!=rpc["id"] or res["result"]["contextId"]!=ctx:
        raise ValueError("Corrélation A2A invalide")
    return {**res["result"]["artifacts"][0]["parts"][0]["data"],"a2a":{"requete":rpc,"retour":res,"url":card["url"]}}

def uploads(fichiers,q):
    blocs=[]
    for f in fichiers:
        for b in extraire(base64.b64decode(f["data"],validate=True),f["name"].split(".")[-1].lower()):
            blocs.append({"source":f["name"]+" · "+b["source"],"texte":b["texte"]})
    return sorted(blocs,key=lambda b:len(mots(q)&mots(b["texte"])),reverse=True)[:8]

def capteurs():
    d=dict(occupation=34,capacite=30,co2=1250,seuil=1000,bruit=76,projecteur="OFF",
           source="Capteurs simulés · TP9 D.3",timestamp=now())
    d["constat"]=f"Occupation +{d['occupation']-d['capacite']} personnes, CO₂ +{d['co2']-d['seuil']} ppm au-dessus du seuil de l’exercice. Bruit {d['bruit']} dB, projecteur {d['projecteur']}."
    return d
