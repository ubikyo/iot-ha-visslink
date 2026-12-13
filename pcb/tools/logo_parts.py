"""Logo pour Fusion : contour de la carte + formes d'encre (texte, pastille) avec leurs contre-formes, en mm vue de face.
Usage : logo_parts.py <out.json> <x0> <y0> <hauteur_mm>"""
import sys, json, tempfile
out, x0, y0, h = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
sys.argv = ["x", tempfile.mktemp(), "0", "0", "1"]
import logo_polys as L
from shapely.ops import unary_union
s = h / L.VH
conv = lambda c: [(round(x0 + px * s, 4), round(y0 + (L.VH - py) * s, 4)) for px, py in c]
ink = unary_union(L.ink)
geo = list(ink.geoms) if hasattr(ink, "geoms") else [ink]
data = {"card": conv(L.card.simplify(0.3).exterior.coords)[:-1],
        "ink": [{"ext": conv(g.simplify(0.3).exterior.coords)[:-1], "holes": [conv(i.coords)[:-1] for i in g.simplify(0.3).interiors]} for g in geo]}
json.dump(data, open(out, "w"))
print("carte %d pts, %d formes d'encre, %d contre-formes" % (len(data["card"]), len(data["ink"]), sum(len(i["holes"]) for i in data["ink"])))
