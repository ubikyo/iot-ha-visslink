#!/usr/bin/env python3
"""Mini client MCP Fusion 360 (HTTP streamable). Usage:
  fusion.py script <fichier.py> [--ro]   -> exécute un script Fusion (def run(ctx))
  fusion.py read '<json object>'          -> fusion_mcp_read
  fusion.py call <tool> '<json args>'
"""
import json, sys, urllib.request
URL = "http://127.0.0.1:27182/mcp"
H = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}

def post(body, sid=None, timeout=300):
    h = dict(H)
    if sid: h["MCP-Session-Id"] = sid
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        txt = r.read().decode()
        sid2 = r.headers.get("MCP-Session-Id")
    if txt.startswith("event:") or txt.startswith("data:"):
        txt = "\n".join(l[5:] for l in txt.splitlines() if l.startswith("data:"))
    return (json.loads(txt) if txt.strip() else None), sid2

def session():
    _, sid = post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "cc", "version": "1"}}})
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    return sid

def call(tool, args):
    sid = session()
    res, _ = post({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": tool, "arguments": args}}, sid)
    if "error" in res:
        return "ERROR: " + json.dumps(res["error"])
    out = []
    for c in res["result"].get("content", []):
        if c.get("type") == "text": out.append(c["text"])
        elif c.get("type") == "image":
            import base64, os
            p = os.environ.get("FUSION_IMG", "/tmp/fusion_shot.png")
            open(p, "wb").write(base64.b64decode(c["data"])); out.append("[image -> %s]" % p)
        else: out.append(json.dumps(c)[:2000])
    if res["result"].get("isError"): out.insert(0, "TOOL ERROR")
    return "\n".join(out)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "script":
        src = open(a[1]).read()
        obj = {"script": src}
        if "--ro" in a: obj["readOnly"] = True
        print(call("fusion_mcp_execute", {"featureType": "script", "object": obj}))
    elif a[0] == "read":
        print(call("fusion_mcp_read", json.loads(a[1])))
    else:
        print(call(a[1], json.loads(a[2])))
