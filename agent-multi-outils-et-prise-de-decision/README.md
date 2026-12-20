# Agent intelligent multi-outils et prise de décision

Une interface React permet de demander un bilan horaire, de détecter les conflits et de suivre les appels aux outils.

Pour utiliser Groq, copier .env.example vers .env et renseigner la clé dans la copie locale.


Ouvrir le dossier du projet dans VS Code. Utiliser Python 3.10 ou ultérieur. Le lecteur PDF pypdf est inclus dans pdf_lib.zip avec sa licence. Garder ce fichier intact. React est déjà compilé dans web/app.js. Groq est requis pour les demandes de l’assistant. Le tableau de bord initial et les tests unitaires fonctionnent localement. Aucune installation npm n’est nécessaire.

## Configuration de Groq

Dans le dossier de serveur.py, compléter le fichier .env avec une clé personnelle obtenue sur https://console.groq.com/keys. Conserver GROQ_MODEL=openai/gpt-oss-20b. Ne jamais partager la clé ou l’archive avec un .env rempli. La clé est lue côté Python. Les demandes et les extraits utiles sont transmis à Groq. Éviter les données confidentielles. Les quotas du compte s’appliquent.

intelligence.py demande au modèle un plan JSON puis agent.py exécute les outils en réutilisant les résultats. Pour tester une décision réelle, demander un rapport global et déplier Plan choisi par Groq puis Voir les étapes. Les 8 tests Python restent indépendants du service. En cas d’échec du service, le chat affiche l’erreur sans simuler une réponse IA.

## Démarrage

Sous Windows, double-cliquer sur **Demarrer.bat** ou exécuter dans le terminal du dossier :

```cmd
python serveur.py --ouvrir
```

Accès local sur http://127.0.0.1:8088. Garder le terminal ouvert. Arrêter avec Ctrl+C. Si le port est occupé, utiliser `python serveur.py --port 8090 --ouvrir`. Le fichier index.html a besoin de l’API Python.

## Importer des documents

Ouvrir Documents → Importer des documents. Sélectionner plusieurs PDF, DOCX, PPTX, TXT, MD ou CSV de 20 Mo maximum chacun. Cocher les sources à consulter, cliquer sur Interroger mes documents et saisir une question contenant les mots recherchés. Le résultat cite les passages qui correspondent le mieux, avec le nom du fichier et la page, la diapositive, le paragraphe ou la ligne.

Pour essayer, importer Enonce_TP8.pdf et Rapport-Master.txt puis rechercher « Schedule_Checker ». La recherche classe les passages par mots-clés. Groq reçoit la question et jusqu’à dix extraits pour rédiger la réponse et sélectionner ses sources. Les images et scans sans texte demandent un OCR préalable. Les PDF complexes peuvent perdre la mise en page des tableaux.

Le serveur local extrait le texte en mémoire. L’onglet conserve les extraits jusqu’au rechargement. Le même nom de fichier remplace la source précédente. Les calculs et le rapport du tableau de bord utilisent toujours les données de l’énoncé. Dans Assistant, revenir à Données du TP8 pour retrouver ces outils.

## Démonstration en classe

1. Dans Vue d’ensemble, sélectionner mardi puis lundi pour comparer les créneaux.
2. Dans Assistant, tester les quatre exemples. Déplier Voir les étapes pour contrôler chaque paramètre et chaque résultat.
3. Générer le rapport global et télécharger le texte ou choisir Imprimer / PDF.
4. Dans Catalogue, tester les outils. Essayer aussi « Cours Robotique », « 5 / 0 » et « 7 - 3 ».
5. Exécuter `python tests.py` pour vérifier les huit groupes de tests.

## Livrables

- TP8.ipynb contient tout le code de l’agent, les sorties exécutées et les réponses aux questions 20 à 25. Pour le relancer dans VS Code, utiliser l’extension Jupyter et un noyau Python avec ipykernel.
- agent.py expose les données, les outils et le moteur de décision. serveur.py expose GET /api/master et POST /api/agent avec le champ JSON question.
- interface.jsx et web/style.css contiennent le code de l’interface React. Après modification du JSX, utiliser Node.js puis `npm install` et `npm run build` dans TP8.
- Rapport-Master.txt donne le résultat de la quatrième demande. resultats.json contient le détail des quatre exécutions.
- Apercu.png montre l’interface réelle. Enonce_TP8.pdf reprend les consignes.

## Limites

Le moteur de référence des tests utilise des règles lexicales. Le chat utilise le modèle Groq pour choisir les outils du catalogue. Utiliser les noms des cours de l’énoncé, les jours de la semaine et les expressions de calcul à deux nombres. Les demandes sont indépendantes. Le volume total est la somme des heures pédagogiques, même quand deux créneaux se chevauchent. Le planning fourni ne décrit que trois créneaux. L’application ne modifie aucune donnée et ne déplace aucun cours.
