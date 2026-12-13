def run(_c):
    c = get_comp("Capot")
    # 1. bloc plein
    s = sketch(c, c.xYConstructionPlane, "Capot - contour"); rect(s, 0, 0, 50, 30)
    f = extrude(c, profiles_at(s, [(25, 15)]), FO.NewBodyFeatureOperation, "profondeur", name="Capot - bloc")
    body = f.bodies.item(0); body.name = "Capot"
    # 2. arêtes verticales
    fillet(c, edges_where(body, lambda a, b, e: near(a[0], b[0]) and near(a[1], b[1]) and abs(a[2] - b[2]) > 10), "R_ext", "Capot - arrondis")
    # 3. coque : on retire la face côté chaudière (z = 0)
    faces = adsk.core.ObjectCollection.create()
    for fc in body.faces:
        bb = fc.boundingBox
        if near(bb.minPoint.z * 10, 0) and near(bb.maxPoint.z * 10, 0): faces.add(fc)
    si = c.features.shellFeatures.createInput(faces, False); si.insideThickness = V("ep")
    sh = c.features.shellFeatures.add(si); sh.name = "Capot - coque"
    # 4. chanfrein du pourtour de la face avant (face d'impression)
    H = pv("profondeur")
    chamfer(c, edges_where(body, lambda a, b, e: near(a[2], H) and near(b[2], H) and (min(a[0], b[0]) < 0.6 or max(a[0], b[0]) > 49.4 or min(a[1], b[1]) < 0.6 or max(a[1], b[1]) > 29.4)), "0.5 mm", "Capot - chanfrein avant")
    print("capot de base OK, faces:", body.faces.count)
