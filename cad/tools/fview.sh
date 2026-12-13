#!/bin/bash
# fview.sh <out.png> <ex,ey,ez direction de l'œil> [visible components csv]
S=$(mktemp -d)
cat > $S/v.py <<PY
import adsk.core, adsk.fusion
def run(_c):
    app = adsk.core.Application.get()
    for i in range(app.documents.count):
        if app.documents.item(i).name == "${FUSION_DOC:-Boîtier Optolink ESP-12S}": app.documents.item(i).activate()
    assert app.activeDocument.name == "${FUSION_DOC:-Boîtier Optolink ESP-12S}"
    d = adsk.fusion.Design.cast(app.activeProduct)
    vis = "${3}".split(",") if "${3}" else None
    if vis:
        for o in d.rootComponent.occurrences: o.isLightBulbOn = o.component.name in vis
    vp = app.activeViewport; cam = vp.camera
    bb = d.rootComponent.boundingBox
    c = adsk.core.Point3D.create((bb.minPoint.x+bb.maxPoint.x)/2,(bb.minPoint.y+bb.maxPoint.y)/2,(bb.minPoint.z+bb.maxPoint.z)/2)
    e = [float(v) for v in "${2}".split(",")]
    cam.target = c; cam.eye = adsk.core.Point3D.create(c.x+e[0]*30, c.y+e[1]*30, c.z+e[2]*30)
    cam.upVector = adsk.core.Vector3D.create(0, 1, 0) if abs(e[1]) < 0.9 else adsk.core.Vector3D.create(0, 0, 1)
    cam.isSmoothTransition = False; cam.isFitView = True; vp.camera = cam; vp.refresh()
PY
python3 "$(dirname "$0")/fusion.py" script $S/v.py >/dev/null
FUSION_IMG="$1" python3 "$(dirname "$0")/fusion.py" read '{"queryType":"screenshot","direction":"current","width":1000,"height":700}' >/dev/null
echo "$1"
