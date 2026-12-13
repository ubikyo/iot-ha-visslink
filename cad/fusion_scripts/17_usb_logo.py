import json
LOGO = json.load(open("/Users/jquintard/Les Manufactures/00 - GIT/iot-ha-visslink/pcb/logo/Seri1_boitier.json"))
def kill(comp, names):
    for n in names:
        for coll in (comp.features, comp.sketches):
            for suffix in ("", " (1)", " (2)"):
                o = coll.itemByName(n + suffix)
                if o: o.deleteMe(); print("supprimé", n + suffix)
def box_cut(comp, body, name, x0, y0, x1, y1, z0, h):
    pl = plane(comp, "%g mm" % z0, name + " - plan")
    s = sketch(comp, pl, name); rect(s, x0, y0, x1, y1)
    extrude(comp, profiles_at(s, [((x0 + x1) / 2, (y0 + y1) / 2)]), FO.CutFeatureOperation, "%g mm" % h, name=name, bodies=[body])
def run(_c):
    cap = get_comp("Capot"); fond = get_comp("Fond")
    kill(cap, ["Capot - fente USB-C", "Capot - crans pourtour 45°", "Capot - crans pourtour"])
    kill(fond, ["Fond - languette USB-C", "Fond - gorges pourtour 45°", "Fond - gorges pourtour", "Fond - logements v2"])
    b = cap.bRepBodies.itemByName("Capot"); fb = fond.bRepBodies.itemByName("Fond")
    # --- USB-C : fenêtre fermée dans la paroi gauche + lamage extérieur pour le surmoulage de la fiche
    box_cut(cap, b, "Capot - lamage USB-C", -1.0, 8.6, 1.1, 21.4, 2.25, 6.75)
    box_cut(cap, b, "Capot - fenêtre USB-C", -1.0, 10.4, 1.75, 19.6, 3.9, 3.6)
    # --- crans continus sur les 4 parois (plus de fente à gauche)
    pz = plane(cap, "0.7 mm", "Capot - plan crans")
    s = sketch(cap, pz, "Capot - crans pourtour")
    bars = [(4, 1.5, 46, 2.05), (4, 27.95, 46, 28.5), (47.95, 4, 48.5, 26), (1.5, 4, 2.05, 26)]
    for r in bars: rect(s, *r)
    extrude(cap, profiles_at(s, [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) for r in bars]), FO.JoinFeatureOperation, "1 mm", name="Capot - crans pourtour", bodies=[b])
    def ridge_edge(a, c, e):
        zok = (near(a[2], 0.7) and near(c[2], 0.7)) or (near(a[2], 1.7) and near(c[2], 1.7))
        ax = (near(a[1], 2.05) and near(c[1], 2.05)) or (near(a[1], 27.95) and near(c[1], 27.95))
        ay = (near(a[0], 2.05) and near(c[0], 2.05)) or (near(a[0], 47.95) and near(c[0], 47.95))
        return zok and (ax or ay) and math.dist(a, c) > 3
    ed = edges_where(b, ridge_edge); print("arêtes crans:", ed.count)
    chamfer(cap, ed, "0.4 mm", "Capot - crans pourtour 45°")
    pg = plane(fond, "0.6 mm", "Fond - plan gorges")
    s = sketch(fond, pg, "Fond - gorges pourtour")
    grooves = [(3.5, 1.65, 46.5, 2.35), (3.5, 27.65, 46.5, 28.35), (47.65, 3.5, 48.35, 26.5), (1.65, 3.5, 2.35, 26.5)]
    for r in grooves: rect(s, *r)
    extrude(fond, profiles_at(s, [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) for r in grooves]), FO.CutFeatureOperation, "1.2 mm", name="Fond - gorges pourtour", bodies=[fb])
    def groove_edge(a, c, e):
        zok = (near(a[2], 0.6) and near(c[2], 0.6)) or (near(a[2], 1.8) and near(c[2], 1.8))
        ax = (near(a[1], 2.35) and near(c[1], 2.35)) or (near(a[1], 27.65) and near(c[1], 27.65))
        ay = (near(a[0], 2.35) and near(c[0], 2.35)) or (near(a[0], 47.65) and near(c[0], 47.65))
        return zok and (ax or ay) and math.dist(a, c) > 3
    ed = edges_where(fb, groove_edge); print("arêtes gorges:", ed.count)
    chamfer(fond, ed, "0.45 mm", "Fond - gorges pourtour 45°")
    # --- logements optiques + barrette J2 (déplacée en x = 12,8)
    pi = plane(fond, "ep_fond", "Fond - face intérieure")
    s = sketch(fond, pi, "Fond - logements v3")
    for p in (IR, PT): crect(s, p[0], p[1], 3.8, 2.2)
    rect(s, 11.5, 9.4, 14.1, 20.8)
    extrude(fond, profiles_at(s, [(IR[0] + 1.7, IR[1]), (PT[0] + 1.7, PT[1]), (12.8, 15.0)]), FO.CutFeatureOperation, "2 mm", negative=True, name="Fond - logements v3", bodies=[fb])
    # --- logo incrusté 0,2 mm dans la face avant : corps séparé à imprimer en blanc
    pl = plane(cap, "profondeur - 0.2 mm", "Capot - plan logo")
    s = sketch(cap, pl, "Logo - carte"); s.isComputeDeferred = True; poly(s, LOGO["card"]); s.isComputeDeferred = False
    f = extrude(cap, profiles_at(s, [(10, 4)]), FO.NewBodyFeatureOperation, "0.2 mm", name="Logo - carte")
    logo = f.bodies.item(0); logo.name = "Logo (blanc)"
    s = sketch(cap, pl, "Logo - encre"); s.isComputeDeferred = True
    for g in LOGO["ink"]:
        poly(s, g["ext"])
        for hle in g["holes"]: poly(s, hle)
    s.isComputeDeferred = False
    exts = [(min(p[0] for p in g["ext"]), min(p[1] for p in g["ext"]), max(p[0] for p in g["ext"]), max(p[1] for p in g["ext"])) for g in LOGO["ink"]]
    col = adsk.core.ObjectCollection.create()
    for pr in s.profiles:
        bb = pr.boundingBox; pb = (bb.minPoint.x * 10, bb.minPoint.y * 10, bb.maxPoint.x * 10, bb.maxPoint.y * 10)
        if any(all(abs(pb[i] - e[i]) < 0.02 for i in range(4)) for e in exts): col.add(pr)
    print("profils d'encre:", col.count, "/", len(exts))
    extrude(cap, col, FO.CutFeatureOperation, "0.2 mm", name="Logo - encre", bodies=[logo])
    tools = adsk.core.ObjectCollection.create(); tools.add(logo)
    ci = cap.features.combineFeatures.createInput(b, tools); ci.operation = FO.CutFeatureOperation; ci.isKeepToolBodies = True
    cf = cap.features.combineFeatures.add(ci); cf.name = "Capot - incrustation logo"
    for o in list(root.occurrences):
        if o.component.name.startswith("PCB"): o.deleteMe()
    print("ok")
