from agent_tp import (addition, celsius_to_fahrenheit, creer_agent,
                      interroger, questions, simulation, RunnableLambda)

assert addition.invoke({"a": 12, "b": 8}) == 20
assert celsius_to_fahrenheit.invoke({"celsius": 25}) == 77
agent = creer_agent(RunnableLambda(simulation))
for q, valeur in zip(questions, ["20", "20", "77", "10", "15", "59", "53.6"]):
    rep, actions = interroger(agent, q)
    print(q, rep)
    assert valeur in rep
assert [a.split("(")[0] for a in actions] == ["addition", "celsius_to_fahrenheit"]
assert len(agent.memory.chat_memory.messages) == 14
agent.memory.clear()
assert not agent.memory.chat_memory.messages
print("Tests réussis.")
