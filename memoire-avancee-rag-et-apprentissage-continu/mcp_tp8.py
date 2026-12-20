"""Serveur MCP stdio minimal, initialisation et outils JSON-RPC."""
import sys,json
from agent import Course_Search,Schedule_Checker
outils={"Course_Search":(Course_Search,"name"),"Schedule_Checker":(Schedule_Checker,"day")}
def rpc(req):
    m=req["method"]; base={"jsonrpc":"2.0","id":req.get("id")}
    if "id" not in req:return
    try:
        if m=="initialize":
            r=dict(protocolVersion="2025-06-18",capabilities={"tools":{"listChanged":False}},serverInfo={"name":"tp9-cours","version":"1.0"})
        elif m=="ping":r={}
        elif m=="tools/list":
            r={"tools":[dict(name=n,description=f.__doc__,inputSchema={"type":"object","properties":{k:{"type":"string"}},"required":[k],"additionalProperties":False}) for n,(f,k) in outils.items()]}
        elif m=="tools/call":
            p=req["params"];f,k=outils[p["name"]];val=p["arguments"][k]
            if not isinstance(val,str):raise ValueError()
            try:r={"content":[{"type":"text","text":json.dumps(f(val),ensure_ascii=False)}],"isError":False}
            except ValueError as ex:r={"content":[{"type":"text","text":str(ex)}],"isError":True}
        else:return {**base,"error":{"code":-32601,"message":"Méthode inconnue"}}
        return {**base,"result":r}
    except (KeyError,TypeError,ValueError):return {**base,"error":{"code":-32602,"message":"Paramètres invalides"}}
if __name__=="__main__":
    for line in sys.stdin:
        try:r=rpc(json.loads(line))
        except Exception:r={"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"JSON invalide"}}
        if r:print(json.dumps(r),flush=True)
