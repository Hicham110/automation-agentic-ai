# Mémoire avancée, RAG et apprentissage continu

Le moteur combine BM25, vecteurs locaux et fusion RRF. Les réponses sont contrôlées à partir des sources et de leurs versions.

Pour utiliser Groq, copier .env.example vers .env et renseigner la clé dans la copie locale.

Les PDF du dossier ressources sont des exemples rédigés pour la version publique. Leurs noms restent compatibles avec le code. Les rapports décrivent les expériences initiales sur les supports du cours. Les mesures peuvent donc différer.


Sous Windows avec Python 3.12, ouvrir Demarrer.bat ou exécuter dans le terminal PowerShell de VS Code depuis ce dossier

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe serveur10.py --ouvrir
```

Si le serveur tourne déjà, ouvrir http://127.0.0.1:8100/ une seule fois. Le premier démarrage charge les agents et les PDF. Le lien Studio TP9 ouvre les sept agents, leurs cartes et leurs outils. Le code React compilé est fourni. Pour reconstruire, utiliser npm install puis npm run build.

## Parcours d’essai

1. Rechercher les volumes horaires. Ouvrir la source TP9 page 4 et le parcours. Tester les quatre modes.
2. Choisir la question sur le dépôt et comparer le 30 novembre et le 2 décembre 2026. Ce sont des règles simulées.
3. Dans Mémoire, saisir « AI Agentic : 17 h » et « Saisie de test ». Relancer la recherche des volumes puis proposer « AI Agentic : 18 h » en choisissant cette entrée. Vérifier les deux versions. Une valeur de 52 h reste candidate.
4. Importer un PDF texte ou un TXT, DOCX, PPTX, CSV ou MD. Utiliser des mots du document avec Mes imports. Le fichier reste associé au profil de navigateur. Un autre profil dispose d’un autre jeton. Le profil local ne remplace pas une authentification institutionnelle. La base SQLite est en clair. Utiliser des documents de démonstration.
5. Ouvrir Graphe et Évaluation. Pour rejouer les tests, lancer `.\.venv\Scripts\python.exe validation.py` puis actualiser. Le fichier validation.json contient les résultats, les rangs et les temps. Le notebook TP10.ipynb contient le code principal et des sorties exécutées. Choisir le noyau Python du dossier .venv.
6. Groq est facultatif pour sélectionner un extrait lors des questions ouvertes. Copier .env.example vers .env puis renseigner GROQ_API_KEY et GROQ_MODEL=openai/gpt-oss-20b si nécessaire. Cocher Groq avant la recherche transmet la question et jusqu’à trois extraits autorisés. Les calculs, dates et relations restent locaux. Les réponses sont extractives. La trace indique le recours au modèle ou le repli local.

Le modèle de vecteurs est une représentation locale à axes thématiques et hachage lexical. Il ne s’agit pas d’un encodeur neuronal. Les questions composées sont séparées par des règles simples. Les corrections vérifiables automatiquement concernent les faits du graphe. Les autres retours nécessitent une revue. Les captures et les mesures du rapport correspondent à une exécution locale sans Groq.

