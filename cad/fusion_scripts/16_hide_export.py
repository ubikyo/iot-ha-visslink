def run(_c):
    for name in ("Capot", "Fond"):
        c = get_comp(name)
        for s in c.sketches: s.isVisible = False
        for p in c.constructionPlanes: p.isLightBulbOn = False
    print("esquisses masquées")
