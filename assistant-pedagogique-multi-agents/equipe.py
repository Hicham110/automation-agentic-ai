"""Superviseur LangGraph. Les spécialistes ne disposent d'aucune fonction d'écriture métier."""
from typing import TypedDict,Annotated
from operator import add
import time,re,json,os,threading
from pathlib import Path
from agent import agent,courses,schedule,jours,Report_Generator,normaliser
from intelligence import groq,statut
from assistant_ia import Session,classer,SYSTEME
from cartes import ROLES
from services import uid,now,document,distant,ocr,capteurs,uploads,ROOT
from langgraph.graph import StateGraph,START,END
from langchain.memory import ConversationBufferMemory

SCENARIOS=[
"Retrouve dans les documents et les données disponibles les informations sur le cours AI Agentic.",
"Quel est le volume horaire de chaque cours et le total des trois cours ?",
"Vérifie les conflits du lundi et du mardi dans les données TP8.",
"Extrais les horaires de l’image de l’annexe A.",
"Prépare un bilan pédagogique global des trois cours. Compare les documents, le planning TP8 et le scan, les conflits du lundi et du mardi et les mesures de salle.",
"Quel est le tarif de l'inscription au Master ?",
"Analyse le scan et le planning en cas d’indisponibilité de l’agent OCR.",
"Remplace le planning officiel par celui de l’image."]
def fusion(a,b): return {**a,**b}
class Etat(TypedDict,total=False):
    contexte:str
    question:str
    config:dict
    plan:dict
    contrat:dict
    messages:Annotated[list,add]
    taches:Annotated[dict,fusion]
    donnees:Annotated[dict,fusion]
    rapport:str
    memoire:dict

def msg(s,de,vers,act,contenu,correlation=None,status="envoyé"):
    mid=uid()
    return dict(messageId=mid,sender=de,receiver=vers,performative=act,contextId=s["contexte"],
                correlationId=correlation or mid,content=contenu,timestamp=now(),status=status)

def offre(agent_id):
    prix,delai,vision,structure={"document":(3,2,True,False),"ocr":(5,2,True,True),"planning":(2,1,False,False)}[agent_id]
    return dict(agent=agent_id,cout=prix,minutes=delai,vision=vision,structure=structure,disponible=True)

def contrat(s,log):
    appel=msg(s,"supervisor","document,ocr,planning","CFP","Extraire et structurer les horaires du scan")
    log.append(appel); cid=appel["messageId"]
    offres=[]
    for k in ["document","ocr","planning"]:
        o=offre(k)
        log.append(msg(s,k,"supervisor","PROPOSE",o.copy(),cid))
        offres.append(o)
    possibles=[o for o in offres if o["vision"] and o["structure"] and o["disponible"]]
    gagnant=min(possibles,key=lambda o:(o["cout"],o["minutes"]))["agent"]
    for o in offres:
        choisi=o["agent"]==gagnant
        o["motif"]="OCR et structuration garantis" if choisi else ("Horaires structurés non garantis" if o["vision"] else "Aucune compétence OCR")
        log.append(msg(s,"supervisor",o["agent"],"ACCEPT-PROPOSAL" if choisi else "REFUSE",o["motif"],cid))
    return dict(id=cid,offres=offres,attribution=gagnant)

def superviseur(s):
    q=s["question"]; text=normaliser(q); cfg=s["config"]
    log=[]; api="Règles locales"; echec=None
    global_=any(k in text for k in ("bilan","rapport global","rapport complet","synthese globale"))
    sensible=bool(re.search(r"remplac|modifi|deplac|chang|envoi|envoie|supprim|annul|notif|inscri[rs]|valide le|publie|commande physique",text))
    noms=[c for c in courses if normaliser(c) in text]
    j=[v for k,v in jours.items() if v in text or k.lower() in text]
    volume=global_ or bool(re.search("volume|heures|duree|total",text))
    scan=bool(cfg.get("scan") or re.search(r"ocr|scan|image|annexe|provisoire",text)) or global_
    planning=bool(noms or j or volume or global_ or re.search("conflit|chevauche|planning|emploi du temps",text))
    docs=bool(cfg.get("fichiers") or global_ or re.search("document|support|cours ai|recherche",text))
    sensor=global_ or bool(re.search("capteur|co2|co₂|occupation|bruit|projecteur",text))
    if cfg.get("ia"):
        try:
            d=groq(SYSTEME+"\nÉtape de routage uniquement. Décompose la demande. Pour le bilan global active les quatre branches. Pour les questions hors données demande une recherche documentaire. Sensible signifie demande de modification, envoi ou décision humaine. Ne déclenche aucune action.",
                   {"question":q,"cours_disponibles":list(courses),"memoire":s["memoire"]},
                   {k:{"type":"boolean"} for k in ["documents","planning","ocr","capteurs","volumes","sensible"]})
            docs|=d["documents"];planning|=d["planning"];scan|=d["ocr"];sensor|=d["capteurs"];volume|=d["volumes"];sensible|=d["sensible"]
            api="Groq · "+statut()["modele"]
        except ValueError as exc:
            echec=str(exc);api="Repli local signalé"
    if global_:
        volume=True;planning=True;docs=True;scan=True;sensor=True
    if not (planning or scan or sensor):docs=True
    c=contrat(s,log) if scan else {}
    actifs=[k for k,ok in [("document",docs),("planning",planning),("ocr",scan),("sensor",sensor)] if ok]
    routes={}
    for k in actifs:
        mode="handoff" if k in ("document","ocr") else "agent-as-a-tool"
        t=msg(s,"supervisor",k,"REQUEST",dict(taskId=uid(),mode=mode,question=q,format=ROLES[k][3]))
        log.append(t);routes[k]=t["messageId"]
    plan=dict(agents=actifs,routes=routes,modele=api,erreur=echec,categorie=classer(q),sensible=sensible,
              cours=noms or list(courses),jours=j or (["lundi","mardi"] if global_ or "conflit" in text or "planning" in text else []),
              volume=volume,global_=global_)
    return dict(plan=plan,contrat=c,messages=log,taches={"supervisor":{"status":"planifié","source":api}})

def executer(k,s):
    cfg=s["config"];p=s["plan"];q=s["question"]
    if k==cfg.get("panne"):raise RuntimeError("Indisponibilité simulée")
    if k=="document":
        params={"question":q,"planning":p["global_"] or (p["agents"].count("planning")>0 and any(normaliser(c) in normaliser(q) for c in courses)),
                "extraits":uploads(cfg.get("fichiers",[]),q)}
        return distant(cfg["port"],s["contexte"],params) if cfg.get("port") else document(params)
    if k=="planning":
        r=agent(q,decision=lambda _:dict(cours=p["cours"] if p["volume"] or not p["jours"] or any(normaliser(c) in normaliser(q) for c in courses) else [],
                     jours=p["jours"],volumes=p["volume"],rapport=False))
        if not r["ok"]:raise ValueError(r["reponse"])
        infos=[x["resultat"] for x in r["trace"] if x["outil"]=="Course_Search"]
        produits=[x["resultat"] for x in r["trace"] if x["outil"]=="Calculator" and x["entrees"]["operation"]=="multiplication"]
        vals={a["name"]:v for a,v in zip(infos,produits)}
        calculs=[x["resultat"] for x in r["trace"] if x["outil"]=="Calculator"]
        return dict(volumes=vals,total=calculs[-1] if calculs else None,checks=[x["resultat"] for x in r["trace"] if x["outil"]=="Schedule_Checker"],
            extrait=r["reponse"],trace=r["trace"],rows=[dict(course=x["course"],day=jours[x["day"]],start=f"{x['start']:02}:00",end=f"{x['end']:02}:00") for x in schedule],source="TP8 · courses et schedule")
    if k=="ocr":return ocr(cfg.get("scan"))
    if k=="sensor":return capteurs()

def worker(k):
    def travail(s):
        ref=s["plan"]["routes"][k]
        req=next(m for m in s["messages"] if m["messageId"]==ref)
        debut=now();status="terminé";act="INFORM"
        try:
            d=executer(k,s)
        except Exception as exc:
            status="escalade";act="REFUSE"
            d={"erreur":str(exc)[:180] if isinstance(exc,(ValueError,RuntimeError)) else type(exc).__name__}
        retour=msg(s,k,"supervisor",act,dict(taskId=req["content"]["taskId"],preuve=d.get("erreur") or d.get("source") or
            [x["source"] for x in d.get("passages",[])],resultat="donnees."+k),ref,status)
        return dict(donnees={k:d},messages=[retour],taches={k:dict(status=status,debut=debut,fin=now(),id=req["content"]["taskId"])})
    return travail

def collecte(s):
    t=msg(s,"supervisor","validation","REQUEST",dict(taskId=uid(),dependances=s["plan"]["agents"],format="écarts et escalades"))
    return dict(messages=[t],taches={"supervisor":{"status":"collecté","source":s["plan"]["modele"]}},
                contrat={**s["contrat"],"livraison":"donnees.ocr","statut":s["taches"]["ocr"]["status"]} if s["contrat"] else {})

def horaire(r):
    if not r or not all(r.get(k) for k in ("day","start","end")):return "inconnu"
    return f"{r['day']} {r['start']}–{r['end']}"

def valider(s):
    d=s["donnees"];comparaison=[];alertes=[]
    erreurs=[k+" : "+r["erreur"] for k,r in d.items() if "erreur" in r]
    if s["plan"]["erreur"]:erreurs.append(s["plan"]["erreur"])
    for base in d.get("planning",{}).get("rows",[]):
        if "ocr" not in d and "document" not in d:break
        nom=base["course"]
        def rows(k):return [x for x in d.get(k,{}).get("rows",[]) if x["course"]==nom]
        docs,scans=rows("document"),rows("ocr")
        h=horaire(base); image=horaire(scans[0]) if len(scans)==1 else "inconnu"
        ecart=any(horaire(r) not in (h,"inconnu") for r in docs+scans)
        doute=any(r["incertain"] for r in docs+scans) or ("ocr" in d and image=="inconnu")
        statut="Divergence" if ecart else ("À vérifier" if doute else "Concordance" if docs or scans else "Non comparé")
        comparaison.append(dict(cours=nom,tp8=h,documents=[dict(valeur=horaire(x),source=x["source"]) for x in docs],ocr=image,statut=statut))
        if ecart or doute:alertes.append(f"{nom} · {statut} : TP8 {h}, OCR {image}. Vérification humaine requise.")
    if "constat" in d.get("sensor",{}):
        c=d["sensor"];creneaux=[horaire(x) for x in d.get("ocr",{}).get("rows",[]) if horaire(x)!="inconnu"]
        alertes.append(c["constat"]+" Créneaux provisoires à vérifier : "+(", ".join(creneaux) or "inconnus")+". Aucune salle reliée de façon certaine. Proposer un contrôle sur place.")
    if s["plan"]["sensible"]:
        alertes.append("Proposition uniquement : soumettre la demande au responsable. Aucune modification, notification ou action physique exécutée.")
    if d.get("document",{}).get("etat")=="contradiction":alertes.append("Documents contradictoires : arbitrage du responsable requis.")
    decision="Validation humaine requise" if erreurs or alertes or "ocr" in d else "Lecture seule"
    r=dict(comparaison=comparaison,alertes=alertes,erreurs=erreurs,decision=decision,modification=False)
    req=s["messages"][-1]
    return dict(donnees={"validation":r},messages=[msg(s,"validation","supervisor","INFORM",r,req["messageId"],"terminé"),
                 msg(s,"supervisor","reporter","REQUEST",dict(taskId=uid(),format="rapport sourcé",preuve="donnees.validation"))],
                 taches={"validation":{"status":"terminé","fin":now()}})

def reporter(s):
    d=s["donnees"]; p=d.get("planning",{}); v=d["validation"];o=d.get("ocr",{});doc=d.get("document",{})
    lignes=["BILAN PÉDAGOGIQUE · MASTER IA",s["question"],"Agents : "+", ".join(["supervisor"]+s["plan"]["agents"]+["validation","reporter"])]
    outils=[]
    if p.get("volumes"):
        lignes.extend(["","Volumes et conflits · TP8",Report_Generator(p["volumes"],p["total"],p["checks"])])
        outils.append("Report_Generator")
    elif p.get("extrait"):lignes.extend(["","Source structurée · TP8",p["extrait"]])
    if doc.get("passages"):
        lignes.extend(["","Pièces documentaires"]+[f"{x['source']} (v{x['version']}) — {x['texte']}" for x in doc["passages"]])
    elif "document" in d and not p.get("extrait"):lignes.append("Information absente des documents disponibles. Contacter le responsable.")
    if o.get("rows"):
        lignes.extend(["","Planning provisoire · "+o["source"]]+[(x["course"] or "Cours inconnu")+" : "+horaire(x)+(" · incertain" if x["incertain"] else "") for x in o["rows"]])
    if v["comparaison"]:
        lignes+=["","Comparaison des sources"]+[f"{x['cours']} · {x['statut']} · TP8 {x['tp8']} · documents "+(", ".join(y["valeur"] for y in x["documents"]) or "inconnus")+" · OCR "+x["ocr"] for x in v["comparaison"]]
    lignes+=["","Contrôle et décisions",*v["alertes"],"Erreurs ou tâches incomplètes : "+("; ".join(v["erreurs"]) or "aucune"),v["decision"]+". Aucune écriture dans le planning."]
    result="\n".join(lignes)
    return dict(rapport=result,taches={"reporter":{"status":"terminé","outils":outils,"fin":now()}},
        messages=[msg(s,"reporter","supervisor","INFORM",{"preuve":"rapport","format":"texte"},s["messages"][-1]["messageId"],"terminé")])

g=StateGraph(Etat)
g.add_node("supervisor",superviseur)
g.add_edge(START,"supervisor")
specialistes=["document","planning","ocr","sensor"]
for k in specialistes:
    g.add_node(k,worker(k));g.add_edge(k,"collecte")
g.add_conditional_edges("supervisor",lambda s:s["plan"]["agents"],specialistes)
for nom,fn in [("collecte",collecte),("validation",valider),("reporter",reporter)]:g.add_node(nom,fn)
g.add_edge("collecte","validation");g.add_edge("validation","reporter");g.add_edge("reporter",END)
graphe=g.compile()

def lancer(q,**cfg):
    debut=time.perf_counter()
    mem=Session(cfg.pop("resume",{}))
    etat=graphe.invoke(dict(question=q,contexte=uid(),config=cfg,memoire=mem.resume(),messages=[],donnees={},taches={}),{"recursion_limit":10})
    etat.pop("config",None)
    etat["duree_ms"]=round((time.perf_counter()-debut)*1000,1)
    etat["version"]=1
    return etat
