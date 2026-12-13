#!/usr/bin/env python3
"""Recherche de composants JLCPCB/LCSC : jlc.py "mot clé" [n]"""
import json, sys, urllib.request
def search(kw, n=8):
    body = json.dumps({"keyword": kw, "currentPage": 1, "pageSize": n}).encode()
    req = urllib.request.Request("https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList",
        data=body, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    return d["data"]["componentPageInfo"]["list"] or []
if __name__ == "__main__":
    for kw in sys.argv[1].split("|"):
        print("##", kw)
        for c in search(kw, int(sys.argv[2]) if len(sys.argv) > 2 else 8):
            p = c.get("componentPrices") or [{}]
            print("  %-9s %-6s stk=%-7s $%-7s %-28s %-14s %s" % (c.get("componentCode"), c.get("componentLibraryType"), c.get("stockCount"),
                  p[0].get("productPrice"), (c.get("componentModelEn") or "")[:28], (c.get("componentSpecificationEn") or "")[:14], (c.get("describe") or "")[:70]))
