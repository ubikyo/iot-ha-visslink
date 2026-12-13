POSTS = [(5.0, 5.0), (47.0, 3.0), (10.0, 26.0)]
def kill(comp, feats, sketches):
    for n in feats:
        f = comp.features.itemByName(n)
        if f: f.deleteMe(); print("feature supprimée:", n)
    for n in sketches:
        s = comp.sketches.itemByName(n)
        if s: s.deleteMe(); print("esquisse supprimée:", n)
def run(_c):
    cap = get_comp("Capot"); fond = get_comp("Fond")
    kill(cap, ["Capot - encoche câble JST (1)", "Capot - puits et appuis (1)"], ["Capot - encoche câble JST", "Capot - puits et appuis"])
    kill(fond, ["Fond - logements (2)"], ["Fond - logements"])
    b = cap.bRepBodies.itemByName("Capot")
    # puits de lumière + appuis PCB (appui déplacé : le module occupe maintenant la droite)
    pl = plane(cap, "profondeur - ep_av", "Capot - intérieur face avant")
    s = sketch(cap, pl, "Capot - puits et appuis v2")
    for p in (IR, PT): circ(s, p[0], p[1], pv("d_tube"))
    for p in POSTS: circ(s, p[0], p[1], 2.0)
    extrude(cap, profiles_at(s, [(IR[0] + 1.9, IR[1]), (PT[0] + 1.9, PT[1]), IR, PT] + POSTS), FO.JoinFeatureOperation,
            "profondeur - ep_av - ep_fond - pcb_ep", negative=True, name="Capot - puits et appuis v2", bodies=[b])
    # les puits doivent rester ouverts : on reperce les fenêtres LED
    pf = plane(cap, "profondeur", "Capot - face avant")
    s = sketch(cap, pf, "Capot - fenêtres LED v2")
    for p in (IR, PT): circ(s, p[0], p[1], pv("d_led"))
    extrude(cap, profiles_at(s, [IR, PT]), FO.CutFeatureOperation, "profondeur - ep_fond - pcb_ep", negative=True, name="Capot - fenêtres LED v2", bodies=[b])
    # fenêtre du connecteur JST dans la paroi GAUCHE (fiche branchée de l'extérieur)
    pj = plane(cap, "ep_fond + pcb_ep - 0.2 mm", "Capot - plan fenêtre JST")
    s = sketch(cap, pj, "Capot - fenêtre JST")
    rect(s, -1.0, 12.7, 2.2, 17.3)
    extrude(cap, profiles_at(s, [(0.8, 15.0)]), FO.CutFeatureOperation, "3.6 mm", name="Capot - fenêtre JST", bodies=[b])
    # fond : logements optiques + barrette de flash éventuelle (J2 déplacée à gauche)
    fb = fond.bRepBodies.itemByName("Fond")
    pi = plane(fond, "ep_fond", "Fond - face intérieure")
    s = sketch(fond, pi, "Fond - logements v2")
    for p in (IR, PT): crect(s, p[0], p[1], 3.8, 2.2)
    rect(s, 10.7, 9.4, 13.3, 20.8)
    extrude(fond, profiles_at(s, [(IR[0] + 1.7, IR[1]), (PT[0] + 1.7, PT[1]), (12.0, 15.0)]), FO.CutFeatureOperation, "2 mm", negative=True, name="Fond - logements v2", bodies=[fb])
    for o in list(root.occurrences):
        if o.component.name.startswith("PCB"): o.deleteMe()
    print("ok")
