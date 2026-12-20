import streamlit as st
from agent_tp import CLE, MODELE, RunnableLambda, creer_agent, interroger, modele, questions, simulation

st.set_page_config(page_title="TP 6 · Agent de calcul", page_icon=":material/calculate:")
s = st.session_state
with st.sidebar:
    st.header("Réglages")
    mode = st.segmented_control("Mode", ["Local", "Groq"], default="Local",
                                required=True, key="mode")
    online = mode == "Groq"
    t = st.slider("Température du modèle", 0.0, 1.0, 0.2, 0.1, disabled=not online)
    st.caption(MODELE if online else "Simulation à règles fixes, sans appel réseau.")
    reset = st.button("Nouvelle conversation", icon=":material/refresh:", key="reset", width="stretch")
    st.caption("Changer de mode ou de température réinitialise la mémoire.")
    st.divider()
    st.subheader("Exemples du TP")
    choix = None
    for i, label in enumerate(["12 + 8", "Rappeler le calcul", "25 °C en °F", "4 + 6",
                               "Ajouter 5 au résultat", "Convertir le résultat", "Addition puis conversion"]):
        if st.button(label, key=f"ex{i}", width="stretch"):
            choix = questions[i]

st.caption("TP 6   /   AGENT REACT")
st.title("Assistant de calcul")
if online and not CLE:
    st.info("Ajoutez votre clé Groq dans .env sous APIname_KEY puis relancez le chat. Le mode Local reste disponible.")
    st.stop()
if reset or s.get("config_agent") != (mode, t):
    s.agent = creer_agent(modele(t) if online else RunnableLambda(simulation))
    s.messages = []
    s.config_agent = (mode, t)

st.caption(f"{mode}  ·  {len(s.messages)} échange(s) en mémoire")
if not s.messages and not choix:
    with st.container(border=True):
        st.subheader("Quel calcul voulez-vous faire ?")
        st.markdown("Essayez **Calcule 12 + 8**, puis **Rappelle-moi le calcul précédent**.")
        st.caption("Pour utiliser les deux outils, choisissez « Addition puis conversion » dans la barre latérale.")

def afficher(q, rep, actions):
    with st.chat_message("user"):
        st.text(q)
    with st.chat_message("assistant"):
        st.text(rep)
        if actions:
            with st.expander("Voir les appels d’outils"):
                for action in actions:
                    st.code(action, language=None, wrap_lines=True)

for tour in s.messages:
    afficher(*tour)
q = st.chat_input("Saisissez un calcul ou une conversion", key="question") or choix
if q:
    with st.spinner("Calcul en cours…"):
        try:
            rep, appels = interroger(s.agent, q)
        except Exception as exc:
            code = getattr(exc, "status_code", None)
            if code == 404:
                st.error(f"Groq 404 — modèle {MODELE} introuvable ou inaccessible. Vérifiez GROQ_MODEL dans .env, les permissions du projet et GROQ_BASE_URL si définie. Relancez Streamlit.")
                st.stop()
            if code in (401, 403, 429):
                st.error({401:"Clé Groq invalide. Vérifiez APIname_KEY.",403:"Accès refusé. Vérifiez les permissions du projet Groq.",429:"Limite Groq atteinte. Réessayez plus tard."}[code])
                st.stop()
            import re
            details = getattr(exc, "body", None)
            details = details if isinstance(details, dict) else {}
            if isinstance(details.get("error"), dict):
                details = details["error"]
            motif = details.get("code") or details.get("type") or "non précisé"
            message = str(details.get("message") or getattr(exc, "message", "") or "Aucun détail reçu.")
            diagnostic = f"{type(exc).__name__} · HTTP {code or 'indisponible'} · {motif} — {message}"
            if CLE:
                diagnostic = diagnostic.replace(CLE, "[clé masquée]")
            diagnostic = re.sub(r"gsk_[A-Za-z0-9_-]+", "[clé masquée]", diagnostic)
            st.error("La demande a échoué. Détail du diagnostic ci-dessous.")
            st.text(diagnostic[:400])
        else:
            s.messages.append((q, rep, appels))
            st.rerun()
