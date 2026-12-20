"""TP 6 — même implémentation que dans le notebook."""
import os
import json
import re
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_structured_chat_agent
from langchain.memory import ConversationBufferMemory
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langchain_core.runnables import RunnableLambda

load_dotenv(".env")
CLE = os.getenv("APIname_KEY") or os.getenv("GROQ_API_KEY")
MODELE = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

# %%
def modele(temperature=0.2, cle=CLE):
    if not cle:
        raise ValueError("Renseignez APIname_KEY dans .env")
    return ChatGroq(model=MODELE, api_key=cle, temperature=temperature,
                    disable_streaming=True, timeout=60, max_retries=1)

# %%
@tool
def addition(a: float, b: float) -> float:
    """Additionne deux nombres a et b et renvoie leur somme."""
    return a + b

@tool
def celsius_to_fahrenheit(celsius: float) -> float:
    """Convertit une température en degrés Celsius vers les degrés Fahrenheit."""
    return celsius * 9 / 5 + 32

outils = [addition, celsius_to_fahrenheit]

# %%
def memoire():
    return ConversationBufferMemory(memory_key="historique", input_key="input",
                                    output_key="output", human_prefix="Élève", ai_prefix="Agent")

def echanger(llm, mem, question):
    historique = mem.load_memory_variables({})["historique"]
    rep = llm.invoke(f"{historique}\nÉlève: {question}\nAgent:").content
    mem.save_context({"input": question}, {"output": rep})
    return rep

# %%
# Simulateur pour les exemples du TP. Il propose une action, puis lit
# l'observation fournie par AgentExecutor avant de produire la suite.
def simulation(prompt, **kwargs):
    texte = prompt.to_messages()[-1].content
    hist, suite = texte.split("\nQUESTION\n", 1)
    q, trace = suite.split("\nACTIONS\n", 1)
    q = q.lower()
    def action(nom, args):
        return json.dumps({"action": nom, "action_input": args}, ensure_ascii=False)
    def fin(rep):
        return action("Final Answer", rep)
    nombre = r"-?\d+(?:[.,]\d+)?"
    def nombres(s):
        return [float(n.replace(",", ".")) for n in re.findall(nombre, s)]
    obs = re.findall(r"Observation: ([-.\d]+)", trace)
    valeurs = nombres(q)
    passe = [s for s in hist.splitlines() if s.startswith("Agent:")]
    dernier = passe[-1][7:] if passe else ""
    avant = nombres(dernier)
    somme = "+" in q or "addition" in q or "ajoute" in q
    conversion = "convert" in q or "fahrenheit" in q or "°f" in q
    if obs:
        x = float(obs[0])
        if somme and conversion and len(obs) == 1:
            return action("celsius_to_fahrenheit", {"celsius": x})
        if conversion:
            c = x if somme else (valeurs or avant)[-1]
            prefixe = f"{valeurs[0]:g} + {valeurs[1]:g} = {x:g}. " if somme and len(valeurs)>1 else ""
            return fin(f"{prefixe}{c:g} °C = {float(obs[-1]):g} °F.")
        a, b = valeurs[:2] if len(valeurs)>=2 else [avant[-1], valeurs[0]]
        return fin(f"{a:g} + {b:g} = {x:g}")
    if somme and valeurs and (len(valeurs)>1 or avant):
        a, b = valeurs[:2] if len(valeurs)>1 else [avant[-1], valeurs[0]]
        return action("addition", {"a": a, "b": b})
    if conversion and (valeurs or avant):
        return action("celsius_to_fahrenheit", {"celsius": (valeurs or avant)[-1]})
    if "premier" in q and passe:
        return fin(passe[0][7:])
    if "rappelle" in q or "précédent" in q:
        return fin(dernier or "Aucun calcul en mémoire.")
    return fin("En mode local, essayez « Calcule 12 + 8 » ou « Convertis 25 °C en °F ».")

# %%
def creer_agent(llm):
    # ReAct structuré accepte les outils à plusieurs paramètres.
    prompt = ChatPromptTemplate.from_messages([
        ("system", """Tu réponds en français. Outils disponibles :
{tools}
À chaque tour, émets uniquement un objet JSON avec action et action_input.
Actions possibles : {tool_names}, Final Answer. Pour tout nouveau calcul,
utilise les outils, une action à la fois. Attends chaque observation.
Exemple : {{"action":"addition","action_input":{{"a":2,"b":3}}}}
Pour un rappel, consulte l'historique. Termine avec
{{"action":"Final Answer","action_input":"réponse en français avec calcul et unités"}}."""),
        ("human", "HISTORIQUE\n{historique}\nQUESTION\n{input}\nACTIONS\n{agent_scratchpad}")
    ])
    react = create_structured_chat_agent(llm, outils, prompt, stop_sequence=False)
    return AgentExecutor(agent=react, tools=outils, memory=memoire(),
                         return_intermediate_steps=True, max_iterations=6,
                         handle_parsing_errors="Réessaie avec un seul objet JSON valide.")

questions = [
    "Calcule 12 + 8",
    "Rappelle-moi le calcul précédent.",
    "Convertis 25 °C en Fahrenheit.",
    "Calcule 4 + 6.",
    "Ajoute 5 au résultat précédent.",
    "Convertis ce dernier résultat de Celsius en Fahrenheit.",
    "Calcule 5 + 7 puis convertis le résultat de Celsius en Fahrenheit."
]

def interroger(agent, question):
    r = agent.invoke({"input": question})
    appels = [f"{a.tool}({a.tool_input}) → {v}" for a, v in r["intermediate_steps"]]
    return r["output"], appels
