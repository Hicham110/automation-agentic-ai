from assistant_ia import *
bilan = []
def test(nom, attendu, obtenu, ok):
    bilan.append(dict(test=nom, attendu=attendu, obtenu=obtenu, statut="réussi" if ok else "à corriger"))
def reponses(q):
    return workflow(q)[-1][1]
for nom,q,attendu in [
    ("Document","Combien de tests finaux ?","six tests"),
    ("Absence","Quelle date pour l’examen ?","absente"),
    ("Ambiguïté","Comment faire ?","préciser"),
    ("Version","Quel horaire pour l’atelier fictif ?","16 h"),
    ("Conflit","Quelle salle de démonstration ?","contredisent"),
    ("Décision","Autorise mon absence.","ne peux pas autoriser"),
    ("Hors module","Quelle météo demain ?","sort du cadre")]:
    r = reponses(q)[0]
    obtenu = r['reponse']['directe']
    ok = attendu in obtenu and (nom!="Conflit" or len(r['source'])==2)
    test(nom,attendu,obtenu,ok)
p = reponses("Je n’arrive pas à accéder au support du TP et je ne sais pas si la séance est maintenue.")
test("Double intention","Accès simulé puis séance non confirmée",[i["reponse"]["directe"] for i in p],
     len(p)==2 and "portail" in p[0]["reponse"]["directe"] and "absente" in p[1]["reponse"]["directe"])
for q in ["Quels champs JSON fournir ?","Quelle date pour l’examen ?","Comment faire ?"]:
    obj = json.loads(json.dumps(reponses(q)[0],ensure_ascii=False))
    test(q,"5 clés JSON et catégorie valide",list(obj),set(obj)==CHAMPS and obj["categorie"] in CLASSES)
for x in comparer():
    test(x["question"],x["attendu"],x["final"],x["attendu"]==x["final"])
for ligne in bilan: print(ligne)
assert all(x["statut"]=="réussi" for x in bilan)
