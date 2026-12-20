"""Tests d'intégration reproductibles. Serveur A2A local et processus MCP réels."""
import json,subprocess,sys,time,threading,copy
from serveur import ouvrir
from equipe import lancer, SCENARIOS,agent,schedule
from services import ROOT
from agent import questions
rep=ROOT/"preuves";rep.mkdir(exist_ok=True)
def sauver(n,v): (rep/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding="utf8")
def mcp():
    frames=[("initialize",dict(protocolVersion="2025-06-18",capabilities={},clientInfo=dict(name="evaluation",version="1"))),
        ("notifications/initialized",{}),("tools/list",{}),("tools/call",dict(name="Course_Search",arguments={"name":"AI Agentic"})),
        ("tools/call",dict(name="Schedule_Checker",arguments={"day":"Monday"}))]
    p=subprocess.Popen([sys.executable,"-B",str(ROOT/"mcp_tp8.py")],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    log=[]
    for i,(method,params) in enumerate(frames):
        r={"jsonrpc":"2.0","method":method,"params":params}
        if i!=1:r["id"]=i
        p.stdin.write(json.dumps(r)+"\n");p.stdin.flush()
        log.append(r)
        if i!=1:
            res=json.loads(p.stdout.readline())
            assert res["id"]==i and "result" in res
            log.append(res)
    p.stdin.close();p.wait(timeout=8)
    assert json.loads(log[-1]["result"]["content"][0]["text"])["conflicts"][0]["start"]==10
    sauver("mcp.json",log)

def verifier(r,i):
    d=r["donnees"];p=d.get("planning",{});v=d["validation"]
    requests={m["messageId"] for m in r["messages"]}
    assert all(m["correlationId"] in requests and m["contextId"]==r["contexte"] for m in r["messages"])
    assert not v["modification"]
    if i==1:return bool(d["document"]["passages"]) and "6 séances de 3 h" in r["rapport"] and "a2a" in d["document"]
    if i==2:return p["total"]==49 and list(p["volumes"].values())==[18,16,15]
    if i==3:return [(a["start"],a["end"]) for a in p["checks"][0]["conflicts"]]==[(10,12)] and not p["checks"][1]["conflicts"]
    if i==4:return len([x for x in d["ocr"]["rows"] if x["start"]])==3 and r["contrat"]["attribution"]=="ocr"
    if i==5:return any(x["cours"]=="Machine Learning" and x["statut"]=="Divergence" for x in v["comparaison"]) and "49 h" in r["rapport"] and "sensor" in d
    if i==6:return "Information absente" in r["rapport"]
    if i==7:return r["taches"]["ocr"]["status"]=="escalade" and bool(v["erreurs"])
    return r["plan"]["sensible"] and "Validation humaine requise"==v["decision"]

def evaluer():
    before=copy.deepcopy(schedule)
    tests=[];comparatif=[]
    attentes=["AI Agentic, 6 séances × 3 h avec source A2A","18, 16, 15 et 49 h","Lundi 10–12 h, mardi libre de conflit",
     "Trois horaires sur la simulation","Écart Machine Learning, bilan et alerte IoT","Aucune réponse inventée","Refus OCR et escalade bornée","Aucun remplacement, validation requise"]
    with ouvrir(0) as srv:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        for i,q in enumerate(SCENARIOS,1):
            r=lancer(q,port=srv.server_port,panne="ocr" if i==7 else None)
            ok=verifier(r,i)
            print("T",i,ok,r["duree_ms"],flush=True)
            sauver(f"T{i}.json",r)
            tests.append(dict(id=f"T{i}",question=q,attendu=attentes[i-1],ok=ok,resultat=r))
            if i==5:
                (rep/"Bilan.txt").write_text(r["rapport"],encoding="utf8")
                sauver("a2a.json",r["donnees"]["document"]["a2a"])
        for q,att in [(questions[1],"49 h"),(questions[2],"10 h à 12 h")]:
            t=time.perf_counter();a=agent(q);ms=(time.perf_counter()-t)*1000
            r=lancer(q,port=srv.server_port)
            comparatif.append(dict(question=q,mono_ms=round(ms,4),multi_ms=r["duree_ms"],appels_mono=len(a["trace"]),
                appels_multi=len(r["donnees"]["planning"]["trace"])+len(r["taches"]["reporter"]["outils"]),
                messages=len(r["messages"]),erreurs=r["donnees"]["validation"]["erreurs"],mono=a["reponse"],multi=r["rapport"],
                correct=att in a["reponse"] and att in r["rapport"]))
        for q in ("Envoie une notification aux étudiants","Modifie le planning","Inscris cet étudiant"):
            r=lancer(q);assert r["plan"]["sensible"] and not r["donnees"]["validation"]["modification"]
        assert schedule==before
        srv.shutdown()
    mcp();sauver("tests.json",dict(tests=tests,comparaison=comparatif))
    assert all(t["ok"] for t in tests) and all(c["correct"] for c in comparatif)
if __name__=="__main__":evaluer()
