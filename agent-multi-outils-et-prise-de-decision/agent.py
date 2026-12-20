"""TP8 — Assistant pédagogique multi-outils. Python 3.10+."""
import inspect
import math
import re
import unicodedata
from itertools import combinations

courses = {
    "AI Agentic": {"sessions": 6, "hours_per_session": 3, "level": "Master"},
    "Machine Learning": {"sessions": 8, "hours_per_session": 2, "level": "Master"},
    "Deep Learning": {"sessions": 5, "hours_per_session": 3, "level": "Master"}
}
schedule = [
    {"course":"AI Agentic","day":"Monday","start":9,"end":12},
    {"course":"Machine Learning","day":"Monday","start":10,"end":12},
    {"course":"Deep Learning","day":"Tuesday","start":14,"end":17}
]
jours = dict(zip("Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split(),
                 "lundi mardi mercredi jeudi vendredi samedi dimanche".split()))
questions = [
    "Combien d’heures comporte le cours AI Agentic ?",
    "Quel est le volume horaire total des trois cours ?",
    "Existe-t-il des conflits dans l’emploi du temps du lundi ?",
    "Génère un rapport global présentant le volume horaire des cours et les éventuels conflits."
]

def normaliser(s):
    return "".join(c for c in unicodedata.normalize("NFD",s.casefold())
                   if not unicodedata.combining(c)).replace("’","'").strip()

def Course_Search(name: str) -> dict:
    """Rechercher un cours par son nom et retrouver son niveau et ses séances."""
    for titre, infos in courses.items():
        if normaliser(titre) == normaliser(name):
            return {"name":titre, **infos}
    raise ValueError(f"Cours introuvable : {name}. Cours disponibles : {', '.join(courses)}.")

def Calculator(operation: str, a: float, b: float) -> float:
    """Calculer une addition, une multiplication ou une division de deux nombres."""
    if not all(type(x) in (int,float) and math.isfinite(x) for x in (a,b)):
        raise ValueError("Deux nombres finis sont nécessaires.")
    if operation in ("addition","+"):
        return float(a+b)
    if operation in ("multiplication","*","×","x"):
        return float(a*b)
    if operation in ("division","/","÷"):
        if b == 0:
            raise ValueError("Division par zéro impossible.")
        return a/b
    raise ValueError("Opération non prise en charge. Utilisez +, × ou /.")

def Schedule_Checker(day: str) -> dict:
    """Détecter les intersections strictes des créneaux d’une journée."""
    key = next((k for k,v in jours.items() if normaliser(day) in (v,k.lower())),None)
    if not key:
        raise ValueError("Jour inconnu. Précisez un jour de la semaine.")
    slots = [s for s in schedule if s["day"] == key]
    conflits = []
    for a,b in combinations(slots,2):
        debut,fin = max(a["start"],b["start"]),min(a["end"],b["end"])
        if debut < fin:
            conflits.append({"courses":[a["course"],b["course"]],"start":debut,"end":fin})
    return {"day":jours[key],"count":len(slots),"conflicts":conflits}

def decrire(bilan):
    jour = bilan["day"].capitalize()
    if not bilan["count"]:
        return f"{jour} : aucun créneau fourni."
    if not bilan["conflicts"]:
        return f"{jour} : aucun conflit."
    return "\n".join(f"{jour} : {' et '.join(c['courses'])} se chevauchent de {c['start']} h à {c['end']} h."
                     for c in bilan["conflicts"])

def Report_Generator(volumes: dict, total: float, checks: list) -> str:
    """Synthétiser les volumes et les conflits vérifiés, sans modifier le planning."""
    lignes = ["Bilan du Master",*(f"{k} : {v:g} h" for k,v in volumes.items()),
              f"Volume horaire total : {total:g} h.","",*(decrire(c) for c in checks)]
    if any(c["conflicts"] for c in checks):
        lignes.append("Recommandation : faire valider un autre créneau par le responsable de formation.")
    return "\n".join(lignes)

# %%
def fiche(fn):
    sig = inspect.signature(fn)
    return {"name":fn.__name__, "description":fn.__doc__,
            "parameters":{k:p.annotation.__name__ for k,p in sig.parameters.items()},
            "returns":sig.return_annotation.__name__}

catalogue = {f.__name__: {**fiche(f),"fonction":f}
             for f in (Course_Search, Calculator, Schedule_Checker, Report_Generator)}

def catalogue_public():
    return [{k:v for k,v in item.items() if k!="fonction"} for item in catalogue.values()]

# %%
def analyser(question):
    """Extraire les intentions et les paramètres sans exécuter le texte saisi."""
    q = normaliser(question)
    nombre = r"(-?\d+(?:[.,]\d+)?)"
    calc = re.fullmatch(r"(?:calcule(?:r)?\s*)?"+nombre+r"\s*([+*/÷×x%-])\s*"+nombre+r"\s*[?=]?",q)
    if calc:
        a,op,b = calc.groups()
        return {"calcul":[op,float(a.replace(",",".")),float(b.replace(",","."))]}
    noms = [nom for nom in courses if re.search(r"\b"+re.escape(normaliser(nom))+r"\b",q)]
    days = [v for k,v in jours.items() if re.search(r"\b(?:"+v+"|"+k.lower()+r")\b",q)]
    rapport = bool(re.search(r"\b(rapport|bilan|synthese)\b",q))
    planning = bool(days or re.search(r"conflit|chevauche|planning|emploi du temps",q))
    global_ = bool(re.search(r"\b(global|tous|total|trois|ensemble|des cours|du master)\b",q))
    volume = bool(re.search(r"volume|heures?|duree|total|charge horaire",q))
    if not noms and not global_ and not rapport and (not planning or volume):
        if q.strip(" ?") in ("","bonjour","aide","volume horaire","cours","combien d'heures"):
            raise ValueError("Précisez un cours, un jour ou demandez un rapport global.")
        nom = re.split(r"\bcours\s+|\bde\s+",question,flags=re.I)[-1].strip(" ?.")
        noms = [nom]
    if not noms and (rapport or volume or (global_ and not planning)):
        noms = list(courses)
    if not days and (planning or rapport):
        days = list(dict.fromkeys(jours[s["day"]] for s in schedule))
    return {"cours":noms,"jours":days,"volumes":volume or rapport,"rapport":rapport}

# %%
def agent(question, limite=12, decision=analyser):
    """Plan conditionnel avec journal et budget d’appels par requête."""
    trace,plan = [],{}
    def appeler(nom,*args):
        if len(trace)>=limite:
            raise ValueError("Limite d’appels atteinte. Analyse interrompue.")
        outil = catalogue[nom]
        etape = {"outil":nom,"entrees":dict(zip(outil["parameters"],args))}
        trace.append(etape)
        try:
            r = outil["fonction"](*args)
            valide = type(r).__name__ == outil["returns"]
            if nom=="Course_Search":
                valide = valide and all(k in r for k in ["name","level","sessions","hours_per_session"]) and all(
                    type(r[k]) is int and r[k]>0 for k in ["sessions","hours_per_session"])
            if nom=="Calculator":
                valide = valide and math.isfinite(r)
            if nom=="Schedule_Checker":
                valide = valide and {"day","count","conflicts"} <= r.keys() and isinstance(r["conflicts"],list)
            if not valide:
                raise ValueError("Résultat inattendu de "+nom)
            etape["resultat"] = r
            return r
        except Exception as exc:
            etape["erreur"] = str(exc) if isinstance(exc,ValueError) else "Erreur de "+nom
            raise ValueError(etape["erreur"]) from exc
    try:
        plan = decision(question)
        if "calcul" in plan:
            reponse = f"Résultat : {appeler('Calculator',*plan['calcul']):g}"
        else:
            lignes,volumes,checks = [],{},[]
            total = None
            for nom in plan["cours"]:
                info = appeler("Course_Search",nom)
                n,h = info["sessions"],info["hours_per_session"]
                ligne = f"{nom} · {info['level']} · {n} séances de {h} h"
                if plan["volumes"]:
                    v = appeler("Calculator","multiplication",n,h)
                    volumes[nom] = v
                    total = v if total is None else appeler("Calculator","addition",total,v)
                    ligne += f" = {v:g} h"
                lignes.append(ligne)
            if len(volumes)>1:
                lignes.append(f"Volume horaire total : {total:g} h.")
            for jour in plan["jours"]:
                bilan = appeler("Schedule_Checker",jour)
                checks.append(bilan)
                lignes.append(decrire(bilan))
            reponse = appeler("Report_Generator",volumes,total,checks) if plan["rapport"] else "\n".join(lignes)
        return {"ok":True,"reponse":reponse,"plan":plan,"trace":trace}
    except (ValueError,OverflowError) as exc:
        return {"ok":False,"reponse":str(exc),"plan":plan,"trace":trace}

def donnees():
    return {"courses":courses,"schedule":schedule,"jours":jours,"questions":questions,
            "catalogue":catalogue_public(),"bilan":agent(questions[3])}
