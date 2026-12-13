def run(_c):
    for o in root.occurrences:
        if o.component.name.startswith("PCB"): print("déjà importé"); return
    im = app.importManager
    opt = im.createSTEPImportOptions("/Users/jquintard/Les Manufactures/00 - GIT/iot-ha-visslink/pcb/docs/Optolink_ESP12S.step")
    opt.isViewFit = False
    n0 = root.occurrences.count
    im.importToTarget(opt, root)
    occ = root.occurrences.item(root.occurrences.count - 1)
    occ.component.name = "PCB (KiCad)"
    m = adsk.core.Matrix3D.create(); m.translation = adsk.core.Vector3D.create(-10.0, 13.0, pv("ep_fond") / 10)
    occ.transform2 = m
    if design.snapshots.hasPendingSnapshot: design.snapshots.add()
    bb = occ.boundingBox
    print("PCB", [round(v * 10, 2) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)])
