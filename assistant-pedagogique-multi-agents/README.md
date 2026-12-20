# Assistant pédagogique multi-agents

Un superviseur LangGraph coordonne sept agents pour comparer des plannings, lire une image et expliquer les écarts.

Pour utiliser Groq, copier .env.example vers .env et renseigner la clé dans la copie locale.

Les PDF du dossier ressources sont des exemples rédigés pour la version publique. Leurs noms restent compatibles avec le code. Les rapports décrivent les expériences initiales sur les supports du cours. Les mesures peuvent donc différer.


## Ouvrir le projet

Dans VS Code, ouvrir le dossier du projet. Sous Windows, double-cliquer sur Demarrer.bat. Python 3.12 est recommandé. L’installation initiale télécharge LangGraph, RapidOCR et les dépendances. Les modèles OCR sont inclus dans le paquet RapidOCR. Le code React est déjà compilé.

Commandes manuelles depuis le dossier du projet dans CMD

```cmd
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe serveur.py --ouvrir
```

Le serveur écoute uniquement sur http://127.0.0.1:8099. Si le serveur est déjà lancé, ouvrir ce lien directement. Fermer la console ou utiliser Ctrl+C pour l’arrêter lorsqu’il a été lancé dans le terminal.

## Groq et confidentialité

Dans une nouvelle installation, copier .env.example en .env puis remplir GROQ_API_KEY. Le modèle par défaut est openai/gpt-oss-20b. L’installation sur le poste d’origine peut référencer le .env du TP8 via configuration_locale.txt. Un .env placé dans ce dossier prend la priorité sur cette référence. Les variables d’environnement Python ont priorité sur les fichiers. Redémarrer le serveur après modification. Ne jamais envoyer la clé, le fichier .env, configuration_locale.txt ou sessions/ avec le projet.

Groq pilote le routage du superviseur. La question, les champs groupe et projet, les noms des cours et les jours disponibles sont transmis au fournisseur. Les pièces jointes et l’OCR sont traités localement. Les spécialistes utilisent des outils déterministes. En cas de panne, le rapport indique le repli sur les règles locales. La mémoire persistante conserve un résumé de session dans sessions/ et le navigateur garde un identifiant local. Une nouvelle session ne supprime pas les anciens fichiers de synthèse.

## Démonstration

1. Dans Cartes des agents, regarder les sept fiches puis exporter les JSON. La carte de découverte A2A du Document Agent est accessible à http://127.0.0.1:8099/.well-known/agent-card.json.
2. Revenir à Espace de travail. Choisir Bilan global et cliquer sur Lancer l’analyse. Le premier chargement du moteur OCR peut prendre plusieurs secondes.
3. Le PDF du sujet reçu contient cinq pages sans annexe A. Le fichier ressources/simulation.png est une simulation, jamais une preuve officielle. Pour un scan réel, choisir Importer à côté du planning, puis une image ou une page PDF. Les créneaux du planning de démonstration sont délibérément différents de la base. Les horaires réels restent à vérifier.
4. Utiliser Ajouter pour les supports du module, séparément du scan. La recherche lexicale retient au plus huit passages importés. La lecture du planning vise les trois cours de l’énoncé et des lignes contenant un jour et deux heures. Les horaires illisibles sont marqués inconnus. Contrôler les résultats des tableaux complexes.
5. Rapport permet de télécharger le texte, les traces JSON ou d’imprimer en PDF. Dans Coordination, vérifier les messages et l’état partagé. Aucune opération ne peut envoyer une notification, modifier le planning ou commander un équipement.
6. L’onglet Évaluation charge les résultats enregistrés avec la simulation. Pour vérifier une panne, charger T7 puis lancer l’analyse. Pour tester la mémoire, renseigner le groupe et le projet puis demander « Rappelle le bilan précédent ».

## Code et preuves

- TP9.ipynb contient le code principal de l’orchestration et les analyses. Ouvrir dans le dossier du projet avec le noyau .venv.
- equipe.py orchestre les agents. services.py gère les sources, l’OCR, les capteurs et le transport documentaire. cartes.py exporte les fiches dans cartes/.
- assistant_ia.py et documents.json reprennent le TP7. agent.py, intelligence.py et documents.py reprennent le TP8. La mémoire ConversationBufferMemory du TP6 est utilisée avec la version compatible de LangChain. Les avertissements de dépréciation n’empêchent pas l’exécution.
- Lancer python tests_tp8.py, puis python evaluation.py dans l’environnement activé. Cette deuxième commande régénère les preuves et les mesures avec le planning fictif. Les ports éphémères inscrits dans preuves/a2a.json correspondent aux tests passés.
- A2A est une implémentation locale limitée à la découverte et à message/send en JSON-RPC. Le spécialiste documentaire est accessible par HTTP dans le même processus. Les autres cartes décrivent des nœuds internes. MCP est un serveur stdio minimal exécuté par evaluation.py. Pour un client MCP, utiliser le Python de .venv et le chemin absolu de mcp_tp8.py en argument. Le graphe ordinaire appelle directement les outils du TP8.
- La démonstration ROS 2 reste une spécification. L’extension vocale facultative est hors périmètre de cette version.
- Pour reconstruire l’interface après modification de interface.jsx, lancer npm install puis npm run build dans ce dossier.

