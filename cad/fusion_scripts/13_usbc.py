POSTS = [(3.4, 3.4), (47.0, 3.0), (14.5, 26.3)]
def kill(comp, names):
    for n in names:
        for coll in (comp.features, comp.sketches):
            for suffix in ("", " (1)", " (2)"):
                o = coll.itemByName(n + suffix)
                if o: o.deleteMe(); print("supprimé", n + suffix)
def run(_c):
    cap = get_comp("Capot"); fond = get_comp("Fond")
    kill(cap, ["Capot - fenêtre JST", "Capot - puits et appuis v2", "Capot - fenêtres LED v2"])
    b = cap.bRepBodies.itemByName("Capot")
    # puits + appuis (appuis hors logo et hors régulateur)
    pl = plane(cap, "profondeur - ep_av", "Capot - intérieur face avant")
    s = sketch(cap, pl, "Capot - puits et appuis v3")
    for p in (IR, PT): circ(s, p[0], p[1], pv("d_tube"))
    for p in POSTS: circ(s, p[0], p[1], 2.0)
    extrude(cap, profiles_at(s, [(IR[0] + 1.9, IR[1]), (PT[0] + 1.9, PT[1]), IR, PT] + POSTS), FO.JoinFeatureOperation,
            "profondeur - ep_av - ep_fond - pcb_ep", negative=True, name="Capot - puits et appuis v3", bodies=[b])
    pf = plane(cap, "profondeur", "Capot - face avant")
    s = sketch(cap, pf, "Capot - fenêtres LED v3")
    for p in (IR, PT): circ(s, p[0], p[1], pv("d_led"))
    extrude(cap, profiles_at(s, [IR, PT]), FO.CutFeatureOperation, "profondeur - ep_fond - pcb_ep", negative=True, name="Capot - fenêtres LED v3", bodies=[b])
    # fente USB-C dans la paroi gauche, ouverte côté chaudière (insertion du PCB)
    s = sketch(cap, cap.xYConstructionPlane, "Capot - fente USB-C")
    rect(s, -1.0, 10.4, 1.7, 19.6)
    extrude(cap, profiles_at(s, [(0.5, 15.0)]), FO.CutFeatureOperation, "ep_fond + pcb_ep + 3.5 mm", name="Capot - fente USB-C", bodies=[b])
    # languette du fond qui referme la fente sous le PCB
    fb = fond.bRepBodies.itemByName("Fond")
    s = sketch(fond, fond.xYConstructionPlane, "Fond - languette USB-C")
    rect(s, 0.05, 10.55, 1.95, 19.45)
    extrude(fond, profiles_at(s, [(1.0, 15.0)]), FO.JoinFeatureOperation, "ep_fond", name="Fond - languette USB-C", bodies=[fb])
    for o in list(root.occurrences):
        if o.component.name.startswith("PCB"): o.deleteMe()
    print("ok")
