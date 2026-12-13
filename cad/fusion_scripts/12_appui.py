POSTS = [(3.4, 3.4), (47.0, 3.0), (10.0, 26.0)]
def run(_c):
    cap = get_comp("Capot"); b = cap.bRepBodies.itemByName("Capot")
    for n in ("Capot - puits et appuis v2", "Capot - fenêtres LED v2"):
        f = cap.features.itemByName(n)
        if f: f.deleteMe()
        s = cap.sketches.itemByName(n)
        if s: s.deleteMe()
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
    for o in list(root.occurrences):
        if o.component.name.startswith("PCB"): o.deleteMe()
    print("ok")
