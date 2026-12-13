def run(_c):
    cap = get_comp("Capot")
    f = cap.features.itemByName("Capot - incrustation logo")
    if f: f.deleteMe()
    logos = [bd for bd in cap.bRepBodies if bd.name.startswith("Logo (blanc)")]
    print("morceaux du logo:", len(logos))
    main = max(logos, key=lambda bd: bd.volume)
    others = adsk.core.ObjectCollection.create()
    for bd in logos:
        if bd != main: others.add(bd)
    if others.count:
        ci = cap.features.combineFeatures.createInput(main, others); ci.operation = FO.JoinFeatureOperation
        cf = cap.features.combineFeatures.add(ci); cf.name = "Logo - réunion"
    main = [bd for bd in cap.bRepBodies if bd.name.startswith("Logo (blanc)")][0]; main.name = "Logo (blanc)"
    b = cap.bRepBodies.itemByName("Capot")
    tools = adsk.core.ObjectCollection.create(); tools.add(main)
    ci = cap.features.combineFeatures.createInput(b, tools); ci.operation = FO.CutFeatureOperation; ci.isKeepToolBodies = True
    cf = cap.features.combineFeatures.add(ci); cf.name = "Capot - incrustation logo"
    print("corps du capot:", [bd.name for bd in cap.bRepBodies], "volume logo %.1f mm3" % (main.volume * 1000))
