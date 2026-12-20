# Assistant pédagogique avec prompt et context engineering

Un assistant Streamlit classe les demandes, recherche des passages dans les documents et cite ses sources.

Pour utiliser Groq, copier .env.example vers .env et renseigner la clé dans la copie locale.


## Depuis VS Code sous Windows

Ouvrir le dossier du projet contenant app.py. Installer les extensions Microsoft Python et Jupyter. Ouvrir Terminal → Nouveau terminal et choisir **Command Prompt (cmd)**. Avec Python 3.12 installé, exécuter les lignes dans cet ordre.

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python tests.py
python -m streamlit run app.py
```

Ouvrir http://localhost:8501 si le navigateur ne s’ouvre pas automatiquement. Arrêter le serveur avec Ctrl+C. Pour les prochains démarrages, activer .venv puis relancer Streamlit.

Pour le notebook, ouvrir **TP7.ipynb**, cliquer sur Select Kernel, sélectionner Python Environments puis .venv et exécuter Run All. Conserver les fichiers JSON dans le dossier. Le code est inclus dans le notebook et repris dans assistant_ia.py pour Streamlit.

## Essai en trois minutes

1. Choisir la question sur le JSON. Ouvrir la trace et vérifier la citation du §14.
2. Démarrer une nouvelle conversation et choisir la double demande. La FAQ simulée propose une piste pour l’accès. Le maintien réel de la séance reste inconnu.
3. Saisir Atlas et Tutorat intelligent dans la barre latérale. Enregistrer puis cliquer sur Reprendre avec le résumé. Demander « Rappelle le sujet du projet ». Seul le projet doit apparaître.
4. Ouvrir Documents pour consulter les sources et Évaluation pour comparer les résultats enregistrés.

## Mode Groq facultatif

Dans .env, compléter GROQ_API_KEY avec une clé personnelle obtenue sur https://console.groq.com/keys puis redémarrer Streamlit ou le noyau. Le modèle se règle avec GROQ_MODEL. Ne jamais transmettre ce fichier rempli. Le mode Groq envoie les questions et les extraits à ce service. Utiliser uniquement des données fictives. Les quotas du fournisseur s’appliquent.

Dans le notebook, passer EN_LIGNE à True pour lancer l’expérience Zero-Shot / Few-Shot et les essais documentaires en ligne. Le tableau comparatif sera enregistré dans comparaison_groq.json. Le moteur Groq classe, contrôle la pertinence et vérifie les propositions. Les textes de réponse sont encadrés par des modèles locaux pour limiter les inventions.

## Périmètre et résultats

Le seul document institutionnel disponible est Enonce_TP7.pdf. documents.json contient son index et des ressources de démonstration rédigées pour les tests. Les horaires, salles et indications de connexion sont fictifs. Pour une évaluation avec trois supports institutionnels, remplacer ou compléter ces entrées par des extraits vérifiés du cours, de la FAQ ou du calendrier. Renseigner les expressions de recherche sans accents et en minuscules, puis redémarrer l’application. Les données du PDF sont indexées manuellement.

Le moteur hors ligne recherche des expressions exactes normalisées. Ses capacités sont limitées aux formulations et intentions prévues. Les 17 contrôles locaux ne constituent pas une mesure de la qualité de Groq. resultats.json conserve le détail des tests, les scores et les sorties intermédiaires. Le prompt figure dans prompt_systeme.txt.

## Schéma de traitement

Demande → séparation des intentions → classification → recherche dans l’index → contrôle des versions et des contradictions → réponse structurée avec citation → orientation si nécessaire.

Le résumé de session ne reprend que le groupe et le sujet. L’historique de discussion reste visible pendant la session et disparaît à la réinitialisation.


Le modèle par défaut openai/gpt-oss-20b utilise le format JSON strict. La comparaison Groq regroupe les six demandes en trois appels, puis la double intention sert à tester le chaînage en ligne. Les exemples de la fonction montrer restent locaux. Exécuter python test_groq.py pour vérifier les requêtes simulées hors ligne.
Dans Documents, sélectionnez les PDF puis cliquez sur Importer les PDF. Dans Discussion, laissez Interroger mes PDF activé pour chercher exclusivement dans vos fichiers. Désactivez cette option pour les exemples du TP et les rappels de mémoire. Les imports sont temporaires et nécessitent du texte sélectionnable. En mode Groq, des extraits sont transmis au fournisseur.
