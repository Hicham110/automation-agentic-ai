# Premier agent IA

Un agent LangChain enchaîne des calculs et réutilise le résultat précédent dans une conversation Streamlit.

Pour utiliser Groq, copier .env.example vers .env et renseigner la clé dans la copie locale.


Ouvrez le dossier avant de lancer **Demarrer.bat**. Sous Windows, utilisez Python 3.12. La première installation télécharge les dépendances et peut prendre plusieurs minutes. Choisissez 1 pour le chat ou 2 pour JupyterLab. Dans Jupyter, exécutez les cellules dans l’ordre.

## Contenu
- **TP6.ipynb** contient l’implémentation complète, les explications et les sorties locales. Il fonctionne indépendamment de agent_tp.py.
- **agent_tp.py** reprend le code du notebook pour l’interface et les tests. Si vous modifiez une définition, reportez le changement dans les deux fichiers.
- **app.py** affiche le chat, les exemples et les appels d’outils.
- **test_tp.py** contrôle les outils, la mémoire et les actions successives.
- **requirements.txt** fixe les versions principales pour conserver ConversationBufferMemory et AgentExecutor demandés dans le TP. LangChain peut afficher un avertissement de dépréciation.

## Installation manuelle sous Windows (cmd)
```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python test_tp.py
python -m streamlit run app.py
```
Pour ouvrir le notebook, lancez `jupyter lab TP6.ipynb` dans l’environnement activé.

## Deux modes
Le simulateur local reconnaît les exemples du TP et quelques formulations simples. Il ne génère pas de texte libre. Pour tester le contexte, envoyez successivement « Calcule 4 + 6 », « Ajoute 5 au résultat précédent » et « Convertis ce dernier résultat de Celsius en Fahrenheit ». Vous devez lire 10, puis 15, puis 59 °F.

Pour le mode IA, créez une clé sur [Groq Console](https://console.groq.com/keys) avec l’offre gratuite selon les quotas disponibles. Dans .env, complétez la ligne APIname_KEY= avec votre clé personnelle. Redémarrez l’application ou le noyau du notebook. Le modèle peut être changé via GROQ_MODEL. Dans le chat, sélectionnez Groq. Les questions et l’historique sont alors transmis à Groq. Ne partagez jamais un .env contenant une clé.

Le changement de mode ou de température efface la conversation. Pour comparer les températures, répétez la même demande de phrase motivante à 0,2 et à 0,9. La formulation peut changer entre les essais.
