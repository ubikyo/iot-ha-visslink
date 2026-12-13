def run(_c):
    col = adsk.core.ObjectCollection.create()
    for o in root.occurrences: col.add(o)
    inp = design.createInterferenceInput(col); inp.areCoincidentFacesIncluded = False
    res = design.analyzeInterference(inp)
    print("interférences:", res.count)
    for r in res:
        bb = r.interferenceBody.boundingBox
        print(" ", r.entityOne.parentComponent.name if hasattr(r.entityOne, "parentComponent") else r.entityOne.objectType, "<->",
              r.entityTwo.parentComponent.name if hasattr(r.entityTwo, "parentComponent") else r.entityTwo.objectType,
              getattr(r.entityOne, "name", ""), "/", getattr(r.entityTwo, "name", ""),
              [round(v * 10, 2) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)], round(r.interferenceBody.volume * 1000, 3), "mm3")
