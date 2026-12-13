def run(_c):
    em = design.exportManager
    for comp_name, body_name, fn in (("Capot", "Capot", "Capot_ASA.stl"), ("Fond", "Fond", "Fond_ASA.stl")):
        c = get_comp(comp_name); b = c.bRepBodies.itemByName(body_name)
        o = em.createSTLExportOptions(b, "/Users/jquintard/Les Manufactures/00 - GIT/iot-ha-visslink/cad/" + fn)
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        o.isBinaryFormat = True; o.sendToPrintUtility = False
        em.execute(o)
        print(fn, "vol", round(b.volume * 1000, 1), "mm3")
    for oc in root.occurrences:
        if oc.component.name == "Logo (blanc)":
            o = em.createSTLExportOptions(oc, "/Users/jquintard/Les Manufactures/00 - GIT/iot-ha-visslink/cad/Capot_logo_blanc_ASA.stl"); o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
            o.isBinaryFormat = True; o.sendToPrintUtility = False; o.isOneFilePerBody = False; em.execute(o); print("Capot_logo_blanc_ASA.stl")
    o = em.createSTEPExportOptions("/Users/jquintard/Les Manufactures/00 - GIT/iot-ha-visslink/cad/Boitier_Optolink_ESP12S.step", root); em.execute(o)
    app.activeDocument.save("Boîtier projet 1 v1.5 : USB-C dans le capot (fenêtre + lamage), logo incrusté blanc 0,2 mm")
    print("exports + sauvegarde OK")
