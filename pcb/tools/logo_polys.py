"""Seri1.svg -> polygones de sérigraphie (carte blanche, texte et pastille évidés), en mm, vue de face (y vers le haut).
Usage : logo_polys.py <out.json> <x0> <y0> <hauteur_mm>"""
import json, sys, math
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
FONT = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
VW, VH, R = 1065.4, 237.4, 35.6          # carte arrondie (unités SVG, déjà transformées)
TEXTS = [  # (texte, x_base, y_base, taille, positions x explicites relatives par caractère ou None)
    ("ESPLINK", 372.69, 188.55, 197.865, None),
    ("HA", 35.057, 187.364, 197.865, None),
    ("2.0", 941.759, 105.088, 83.333, None),
    ("J.Q", 942.549, 189.467, 83.333, [0.0, 26.25, 41.75]),
]
CIRCLE = (287.36, 118.12, 40.646)
class Flat(BasePen):
    def __init__(self, gs): super().__init__(gs); self.rings = []; self.cur = []
    def _moveTo(self, p): self.cur = [p]
    def _lineTo(self, p): self.cur.append(p)
    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, 9):
            t = i / 8; u = 1 - t
            self.cur.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for i in range(1, 7):
            t = i / 6; u = 1 - t
            self.cur.append((u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0], u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1]))
    def _closePath(self):
        if len(self.cur) > 2: self.rings.append(self.cur)
        self.cur = []
    _endPath = _closePath
font = TTFont(FONT); gs = font.getGlyphSet(); cmap = font.getBestCmap(); upem = font["head"].unitsPerEm; hmtx = font["hmtx"]
def glyph_shape(ch):
    g = cmap[ord(ch)]; pen = Flat(gs); gs[g].draw(pen)
    shp = None
    for ring in pen.rings:          # règle pair-impair : les contre-formes se soustraient
        p = Polygon(ring).buffer(0)
        shp = p if shp is None else shp.symmetric_difference(p)
    return shp, hmtx[g][0]
ink = []
for txt, bx, by, size, xs in TEXTS:
    k = size / upem; x = 0.0
    for i, ch in enumerate(txt):
        shp, adv = glyph_shape(ch)
        if xs is not None: x = xs[i] / 1.0
        if shp is not None and not shp.is_empty:
            ink.append(affinity.affine_transform(shp, [k, 0, 0, -k, bx + x, by]))  # y SVG vers le bas
        x += adv * k
ink.append(Point(CIRCLE[0], CIRCLE[1]).buffer(CIRCLE[2], 32))
card = box(0, 0, VW, VH).buffer(-R).buffer(R, 16)
silk = card.difference(unary_union(ink))
out, x0, y0, h = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
s = h / VH
def no_holes(g):
    """découpe en bandes verticales aux abscisses extrêmes de chaque trou -> polygones sans trou (KiCad n'aime pas les trous)"""
    if not g.interiors: return [g]
    xs = sorted({g.bounds[0], g.bounds[2]} | {v for i in g.interiors for v in (Polygon(i).bounds[0], Polygon(i).bounds[2])})
    out = []
    for a, b in zip(xs, xs[1:]):
        part = g.intersection(box(a, -1e4, b, 1e4))
        for q in (part.geoms if hasattr(part, "geoms") else [part]):
            if q.geom_type == "Polygon" and q.area > 1e-6:
                out.extend(no_holes(q) if q.interiors else [q])
    return out
polys = []
geoms = list(silk.geoms) if hasattr(silk, "geoms") else [silk]
conv = lambda c: [(round(x0 + px * s, 4), round(y0 + (VH - py) * s, 4)) for px, py in c]
for g in geoms:
    for q in no_holes(g.simplify(0.3)):
        polys.append({"outer": conv(q.exterior.coords), "holes": []})
json.dump({"polys": polys, "width_mm": VW * s, "height_mm": h}, open(out, "w"))
print("logo : %.2f x %.2f mm, %d polygones, %d trous" % (VW * s, h, len(polys), sum(len(p["holes"]) for p in polys)))
