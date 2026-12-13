def kill(comp, names):
    for n in names:
        f = comp.features.itemByName(n)
        if f: f.deleteMe(); print("supprimé", n)
        s = comp.sketches.itemByName(n)
        if s: s.deleteMe()
def run(_c):
    design.userParameters.itemByName("profondeur").expression = "9.5 mm"
    cap = get_comp("Capot"); fond = get_comp("Fond")
    kill(cap, ["Capot - fente jack"])
    kill(fond, ["Fond - passages broches jack", "Fond - logements"])
    # encoche de sortie du câble JST (ouverte côté chaudière)
    b = cap.bRepBodies.itemByName("Capot")
    s = sketch(cap, cap.xYConstructionPlane, "Capot - encoche câble JST")
    rect(s, 47.0, 13.4, 51.0, 16.6)
    extrude(cap, profiles_at(s, [(49, 15)]), FO.CutFeatureOperation, "ep_fond + pcb_ep + 2.6 mm", name="Capot - encoche câble JST", bodies=[b])
    # logements côté PCB : optiques CMS + barrette de flash éventuelle
    fb = fond.bRepBodies.itemByName("Fond")
    pi = plane(fond, "ep_fond", "Fond - face intérieure")
    s = sketch(fond, pi, "Fond - logements")
    for p in (IR, PT): crect(s, p[0], p[1], 3.8, 2.2)
    rect(s, 28.3, 9.9, 30.9, 22.3)
    extrude(fond, profiles_at(s, [(IR[0] + 1.7, IR[1]), (PT[0] + 1.7, PT[1]), (29.6, 16)]), FO.CutFeatureOperation, "2 mm", negative=True, name="Fond - logements", bodies=[fb])
    # remplacement du PCB importé
    for o in list(root.occurrences):
        if o.component.name.startswith("PCB"): o.deleteMe()
    print("ok")
