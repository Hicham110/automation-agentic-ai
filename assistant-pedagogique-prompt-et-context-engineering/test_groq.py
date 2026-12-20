from assistant_ia import *
import httpx
from unittest.mock import patch

def simuler(self,request,**kwargs):
    data=json.loads(request.content)
    fmt=data["response_format"]["json_schema"]
    assert fmt["strict"] and not data["stream"] and "tools" not in data
    fields=fmt["schema"]["properties"]
    obj={}
    for k in fields:
        if k.startswith("q"):
            obj[k]="pédagogique"
        else:
            obj[k]={"pertinent":True,"etat":"documenté","choix":0}[k]
    return httpx.Response(200,request=request,json={"id":"test","created":1,"model":MODELE,"object":"chat.completion","choices":[{"index":0,"message":{"role":"assistant","content":json.dumps(obj)},"finish_reason":"stop"}]})

with patch.object(httpx.Client,"send",simuler):
    client=Groq(api_key="test-local")
    assert len(comparer(client))==6
    r=workflow("Quels champs JSON fournir ?; Quelle est la date de l’examen ?",client)[-1][1]
    assert len(r)==2 and "categorie" in r[0]["reponse"]["directe"] and "absente" in r[1]["reponse"]["directe"]
print("OK : requêtes Groq simulées, schémas JSON et double intention.")
