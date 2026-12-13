import adsk.core, adsk.fusion, math
app = adsk.core.Application.get()
DOC_NAME = "Boîtier Optolink ESP-12S"
def ensure_doc():
    """Active TOUJOURS le document du boîtier avant d'agir (jamais un autre document ouvert)."""
    for i in range(app.documents.count):
        d = app.documents.item(i)
        if d.name == DOC_NAME:
            if app.activeDocument != d: d.activate()
            return
    raise RuntimeError("Document '%s' non ouvert" % DOC_NAME)
ensure_doc()
design = adsk.fusion.Design.cast(app.activeProduct)
assert app.activeDocument.name == DOC_NAME
root = design.rootComponent
FO = adsk.fusion.FeatureOperations
IR = (30.10, 7.10); PT = (44.60, 7.10); VX, VY = 37.35, 4.60
def P(x, y, z=0.0): return adsk.core.Point3D.create(x / 10, y / 10, z / 10)
def V(e): return adsk.core.ValueInput.createByString(e)
def pv(name): return design.userParameters.itemByName(name).value * 10  # mm
def get_comp(name):
    for o in root.occurrences:
        if o.component.name == name: return o.component
    o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); o.component.name = name; return o.component
def plane(comp, expr, name=None):
    for p in comp.constructionPlanes:
        if name and p.name == name: return p
    i = comp.constructionPlanes.createInput(); i.setByOffset(comp.xYConstructionPlane, V(expr)); p = comp.constructionPlanes.add(i)
    if name: p.name = name
    return p
def sketch(comp, pl, name):
    s = comp.sketches.add(pl); s.name = name; return s
def rect(s, x0, y0, x1, y1): s.sketchCurves.sketchLines.addTwoPointRectangle(P(x0, y0), P(x1, y1))
def crect(s, cx, cy, w, h): rect(s, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
def circ(s, cx, cy, d): s.sketchCurves.sketchCircles.addByCenterRadius(P(cx, cy), d / 20)
def poly(s, pts):
    L = s.sketchCurves.sketchLines
    for a, b in zip(pts, pts[1:] + pts[:1]): L.addByTwoPoints(P(*a), P(*b))
def profiles_at(s, pts):
    """profils les plus petits contenant chacun des points (x,y en mm, coordonnées monde)"""
    col = adsk.core.ObjectCollection.create()
    for (x, y) in pts:
        best = None
        for pr in s.profiles:
            bb = pr.boundingBox  # coordonnées esquisse (cm) ; plans XY décalés : identiques au monde en x,y
            if bb.minPoint.x <= x / 10 <= bb.maxPoint.x and bb.minPoint.y <= y / 10 <= bb.maxPoint.y:
                a = pr.areaProperties().area
                if best is None or a < best[0]: best = (a, pr)
        if best and best[1] not in [col.item(i) for i in range(col.count)]: col.add(best[1])
    return col
def extrude(comp, profs, op, dist_expr, negative=False, name=None, bodies=None):
    ex = comp.features.extrudeFeatures
    i = ex.createInput(profs, op)
    d = adsk.fusion.DistanceExtentDefinition.create(V(dist_expr))
    i.setOneSideExtent(d, adsk.fusion.ExtentDirections.NegativeExtentDirection if negative else adsk.fusion.ExtentDirections.PositiveExtentDirection)
    if bodies is not None:
        col = adsk.core.ObjectCollection.create()
        for b in bodies: col.add(b)
        i.participantBodies = bodies
    f = ex.add(i)
    if name: f.name = name
    return f
def edges_where(body, pred):
    col = adsk.core.ObjectCollection.create()
    for e in body.edges:
        a, b = e.startVertex.geometry, e.endVertex.geometry
        if pred([a.x * 10, a.y * 10, a.z * 10], [b.x * 10, b.y * 10, b.z * 10], e): col.add(e)
    return col
def near(a, b, t=0.02): return abs(a - b) < t
def fillet(comp, edges, expr, name=None):
    i = comp.features.filletFeatures.createInput()
    i.edgeSetInputs.addConstantRadiusEdgeSet(edges, V(expr), True)
    f = comp.features.filletFeatures.add(i)
    if name: f.name = name
    return f
def chamfer(comp, edges, expr, name=None):
    i = comp.features.chamferFeatures.createInput2()
    i.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, V(expr), True)
    f = comp.features.chamferFeatures.add(i)
    if name: f.name = name
    return f
