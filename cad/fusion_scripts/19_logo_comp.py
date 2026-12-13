def run(_c):
    cap = get_comp("Capot")
    f = cap.features.itemByName("Capot - incrustation logo")
    if f: f.deleteMe()
    logos = [bd for bd in cap.bRepBodies if bd.name.startswith("Logo")]
    b = cap.bRepBodies.itemByName("Capot")
    tools = adsk.core.ObjectCollection.create()
    for bd in logos: tools.add(bd)
    ci = cap.features.combineFeatures.createInput(b, tools); ci.operation = FO.CutFeatureOperation; ci.isKeepToolBodies = True
    cf = cap.features.combineFeatures.add(ci); cf.name = "Capot - incrustation logo"
    # composant séparé pour l'export multicolore
    occ = None
    for o in root.occurrences:
        if o.component.name == "Logo (blanc)": occ = o
    if occ is None:
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); occ.component.name = "Logo (blanc)"
    for i, bd in enumerate([bd for bd in cap.bRepBodies if bd.name.startswith("Logo")]):
        nb = bd.moveToComponent(occ); nb.name = "Logo %d" % (i + 1)
    print("logo:", occ.component.bRepBodies.count, "corps ; capot:", [x.name for x in cap.bRepBodies])
