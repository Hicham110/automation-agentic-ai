"""Registre de capacités. L'agent Document est publié en A2A sur le serveur local."""
import json
from pathlib import Path
ROLES = {
"supervisor":("Supervisor Agent","Décomposer la demande, attribuer les tâches et suivre leur état.","Question, session, pièces jointes","Plan, contrats et bilan des tâches","LangGraph · Groq · Contract Net","Aucune écriture dans le planning","Toutes les tâches ont un résultat ou une escalade."),
"document":("Document Agent","Retrouver les sources pertinentes et leurs versions.","Question et extraits autorisés","Passages cités et horaires documentaires","TP7 · recherche · pypdf · A2A","Pas de validation de planning ni de structuration OCR","Une preuve est citée ou l’absence est signalée."),
"planning":("Planning & Course Agent","Rechercher les cours, calculer les heures et contrôler les conflits.","Cours et jours sélectionnés","Volumes, total et conflits calculés","Course_Search · Calculator · Schedule_Checker","Lecture seule, aucun OCR","Calculs traçables ou erreur explicite."),
"ocr":("Multimodal / OCR Agent","Lire les horaires d’un scan et isoler les champs incertains.","Image PNG, JPEG ou page PDF","Texte brut, confiance et créneaux provisoires","RapidOCR · ONNX Runtime","Ne jamais inventer une heure manquante","Chaque valeur a une source ou le statut inconnu."),
"sensor":("Classroom Sensor Agent","Évaluer la salle et transmettre les écarts observés.","Mesures simulées et seuils","Constats datés pour la validation","Simulateur IoT","Aucune commande physique","Mesures, provenance et écarts enregistrés."),
"validation":("Validation Agent","Comparer les sources et bloquer toute modification.","Documents, planning, mesures et OCR","Divergences, inconnues et demande de validation","Fusion tardive · règles de contrôle","Aucune approbation automatique","Chaque divergence ou échec est signalé."),
"reporter":("Reporter Agent","Consolider le bilan et les sources vérifiées.","État validé et traces","Rapport téléchargeable","Report_Generator · TP8","Aucun envoi externe","Rapport produit avec limites et décisions en attente.")}
def carte(k,port=8099):
    nom,mission,entree,sortie,outils,limite,fin=ROLES[k]
    d=dict(id=k,name=nom,description=mission,version="1.0.0",inputs=entree,outputs=sortie,tools=outils,limits=limite,done=fin,
      skills=[dict(id=k,name=nom,description=mission,tags=[k,"master"])],
      defaultInputModes=["text/plain","application/json"],defaultOutputModes=["application/json"],
      capabilities={"streaming":False,"pushNotifications":False},transport="LangGraph interne")
    if k=="ocr":d["defaultInputModes"]=["image/png","image/jpeg","application/pdf"]
    if k=="document":
        d.update(protocolVersion="0.3.0",preferredTransport="JSONRPC",url=f"http://127.0.0.1:{port}/a2a",transport="A2A · JSON-RPC")
    return d
if __name__=="__main__":
    dossier=Path(__file__).with_name("cartes")
    dossier.mkdir(exist_ok=True)
    for k in ROLES:
        (dossier/(k+".json")).write_text(json.dumps(carte(k),ensure_ascii=False,indent=2),encoding="utf8")
