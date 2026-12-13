POSTS = [(2.9, 2.9, 1.8), (47.0, 3.0, 2.0), (14.5, 26.3, 2.0)]
def kill(comp, names):
    for n in names:
        for coll in (comp.features, comp.sketches):
            for suffix in ("", " (1)", " (2)"):
                o = coll.itemByName(n + suffix)
                if o: o.deleteMe(); print("supprimé", n + suffix)
def run(_c):
    cap = get_comp("Capot"); fond = get_comp("Fond")
    kill(cap, ["Capot - crans 45°", "Capot - crans", "Capot - fenêtres LED v3", "Capot - puits et appuis v3"])
    kill(fond, ["Fond - gorges 45°", "Fond - gorges"])
    b = cap.bRepBodies.itemByName("Capot"); fb = fond.bRepBodies.itemByName("Fond")
    # --- appuis + puits (appui bas-gauche hors du logo)
    pl = plane(cap, "profondeur - ep_av", "Capot - intérieur face avant")
    s = sketch(cap, pl, "Capot - puits et appuis v4")
    for p in (IR, PT): circ(s, p[0], p[1], pv("d_tube"))
    for (x, y, d) in POSTS: circ(s, x, y, d)
    extrude(cap, profiles_at(s, [(IR[0] + 1.9, IR[1]), (PT[0] + 1.9, PT[1]), IR, PT] + [(x, y) for x, y, d in POSTS]), FO.JoinFeatureOperation,
            "profondeur - ep_av - ep_fond - pcb_ep", negative=True, name="Capot - puits et appuis v4", bodies=[b])
    pf = plane(cap, "profondeur", "Capot - face avant")
    s = sketch(cap, pf, "Capot - fenêtres LED v4")
    for p in (IR, PT): circ(s, p[0], p[1], pv("d_led"))
    extrude(cap, profiles_at(s, [IR, PT]), FO.CutFeatureOperation, "profondeur - ep_fond - pcb_ep", negative=True, name="Capot - fenêtres LED v4", bodies=[b])
    # --- crans sur tout le pourtour (sauf fente USB-C)
    pz = plane(cap, "0.7 mm", "Capot - plan crans")
    s = sketch(cap, pz, "Capot - crans pourtour")
    bars = [(4, 1.5, 46, 2.05), (4, 27.95, 46, 28.5), (47.95, 4, 48.5, 26), (1.5, 4, 2.05, 9.6), (1.5, 20.4, 2.05, 26)]
    for r in bars: rect(s, *r)
    extrude(cap, profiles_at(s, [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) for r in bars]), FO.JoinFeatureOperation, "1 mm", name="Capot - crans pourtour", bodies=[b])
    def ridge_edge(a, c, e):
        zok = (near(a[2], 0.7) and near(c[2], 0.7)) or (near(a[2], 1.7) and near(c[2], 1.7))
        along_x = (near(a[1], 2.05) and near(c[1], 2.05)) or (near(a[1], 27.95) and near(c[1], 27.95))
        along_y = (near(a[0], 2.05) and near(c[0], 2.05)) or (near(a[0], 47.95) and near(c[0], 47.95))
        return zok and (along_x or along_y) and math.dist(a, c) > 3
    ed = edges_where(b, ridge_edge); print("arêtes crans:", ed.count)
    chamfer(cap, ed, "0.4 mm", "Capot - crans pourtour 45°")
    # --- gorges correspondantes sur le fond
    pg = plane(fond, "0.6 mm", "Fond - plan gorges")
    s = sketch(fond, pg, "Fond - gorges pourtour")
    grooves = [(3.5, 1.65, 46.5, 2.35), (3.5, 27.65, 46.5, 28.35), (47.65, 3.5, 48.35, 26.5), (1.65, 3.5, 2.35, 10.1), (1.65, 19.9, 2.35, 26.5)]
    for r in grooves: rect(s, *r)
    extrude(fond, profiles_at(s, [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) for r in grooves]), FO.CutFeatureOperation, "1.2 mm", name="Fond - gorges pourtour", bodies=[fb])
    def groove_edge(a, c, e):
        zok = (near(a[2], 0.6) and near(c[2], 0.6)) or (near(a[2], 1.8) and near(c[2], 1.8))
        along_x = (near(a[1], 2.35) and near(c[1], 2.35)) or (near(a[1], 27.65) and near(c[1], 27.65))
        along_y = (near(a[0], 2.35) and near(c[0], 2.35)) or (near(a[0], 47.65) and near(c[0], 47.65))
        return zok and (along_x or along_y) and math.dist(a, c) > 3
    ed = edges_where(fb, groove_edge); print("arêtes gorges:", ed.count)
    chamfer(fond, ed, "0.45 mm", "Fond - gorges pourtour 45°")
    # --- V élargi de 0,25 mm (faces latérales + chanfrein d'entrée, pas la face de bout)
    hv = pv("haut_V"); faces = []
    for f in fb.faces:
        bb = f.boundingBox; z0, z1 = bb.minPoint.z * 10, bb.maxPoint.z * 10
        x0, x1, y0, y1 = bb.minPoint.x * 10, bb.maxPoint.x * 10, bb.minPoint.y * 10, bb.maxPoint.y * 10
        if z1 < 0.01 and z0 < -0.5 and x0 > 30 and x1 < 45 and y0 > 3 and y1 < 15 and not (near(z0, -hv) and near(z1, -hv)):
            faces.append(f)
    print("faces du V:", len(faces))
    oi = fond.features.offsetFacesFeatures.createInput(faces, V("0.25 mm"))
    of = fond.features.offsetFacesFeatures.add(oi); of.name = "Fond - V élargi 0,25 mm"
    p = design.userParameters.itemByName("jeu_V"); p.expression = "-0.15 mm"; p.comment = "Jeu du V par côté (négatif = plus gros que la prise). Appliqué : -0,1 à la création puis +0,25 (Décaler les faces)"
    for o in list(root.occurrences):
        if o.component.name.startswith("PCB"): o.deleteMe()
    print("ok")
