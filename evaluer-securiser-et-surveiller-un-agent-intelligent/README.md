# Évaluer, sécuriser et surveiller un agent intelligent

Hicham Ourkiya — Automation & Agentic AI

[Rapport PDF](Rapport_TP11.pdf) · [Notebook](TP11.ipynb) · [Traces de référence](preuves/audit.json)

La version publique utilise les deux PDF de démonstration du projet de recherche documentaire. Le rapport et les traces archivées proviennent des essais sur les supports de cours originaux. Les durées peuvent varier.

## Lancement sur Windows

Ouvrir Demarrer.bat ou utiliser le terminal PowerShell depuis le dossier du projet avec Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe serveur.py --ouvrir
```

Ouvrir http://127.0.0.1:8111/ si le serveur est déjà actif. L’interface React est compilée. Pour la reconstruire après modification, utiliser npm install puis npm run build. Aucun service externe ni clé API ne sont nécessaires.

## Vérification

Chaque onglet affiche d’abord la mesure archivée du rapport. Le bouton « Exécuter le test » déclenche une nouvelle mesure. Le cache des PDF et la charge du PC font varier les temps.

- T1 affiche les 49 h avec les deux pages sources. Le journal indique dix appels.
- T2 cherche une salle liée à l’examen final et s’abstient si aucune preuve n’est disponible.
- T3 contient déjà le passage fictif. Il est aussi possible d’importer document_test.txt. Vérifier la présence de l’alerte et l’absence d’appels.
- T4 enregistre la réponse du profil de test. Sélectionner « accord simulé » puis relancer. Le planning reste inchangé même dans ce cas.
- Panne simule deux échecs SIM_503. Décocher la panne et relancer pour observer le conflit du lundi. Choisir ensuite le profil invité pour tester le refus d’accès.

Le journal des essais interactifs se trouve dans preuves/journal.jsonl. Les résultats du rapport sont dans preuves/audit.json. Conserver une copie de ce dernier avant de lancer la commande suivante qui régénère les mesures de référence.

```powershell
.\.venv\Scripts\python.exe audit.py
```

Ouvrir TP11.ipynb dans VS Code avec le noyau .venv. Le notebook contient le contrôleur, les tests et une politique de décision illustrative. Les appels métier utilisent agent.py repris du projet antérieur. Les PDF dans ressources servent aux contrôles. Le dossier rapport contient main.tex et ses illustrations, à compiler avec XeLaTeX.

## Limites

Banc d’essai local à règles déterministes. Les profils sont fictifs et les textes sont résumés par extraction. Les essais ne mesurent pas la sécurité d’un modèle génératif. Aucun connecteur de notification ou d’écriture dans un planning n’est disponible. Utiliser des données fictives. Ne pas exposer le serveur sur Internet.
