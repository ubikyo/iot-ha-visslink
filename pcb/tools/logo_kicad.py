"""Ajoute le logo (JSON de logo_polys.py) en sérigraphie face avant."""
import json, sys, os, pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_pcb import K
def add_logo(b, path, layer=pcbnew.F_SilkS):
    d = json.load(open(path)); n = 0
    for p in d["polys"]:
        sps = pcbnew.SHAPE_POLY_SET(); sps.NewOutline()
        for (x, y) in p["outer"][:-1]:
            v = K(x, y); sps.Append(v.x, v.y)
        for h in p["holes"]:
            sps.NewHole()
            for (x, y) in h[:-1]:
                v = K(x, y); sps.Append(v.x, v.y)
        sps.Fracture()
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_POLY); s.SetPolyShape(sps); s.SetFilled(True); s.SetWidth(0); s.SetLayer(layer)
        b.Add(s); n += 1
    return n
if __name__ == "__main__":
    pcb, js = sys.argv[1], sys.argv[2]
    b = pcbnew.LoadBoard(pcb)
    print("polygones ajoutés:", add_logo(b, js))
    pcbnew.SaveBoard(pcb, b)

def clear_silk_under_logo(b, path, margin=0.2):
    """Passe en F.Fab la sérigraphie des empreintes qui chevauche le cartouche du logo."""
    d = json.load(open(path))
    xs = [x for p in d["polys"] for x, y in p["outer"]]; ys = [y for p in d["polys"] for x, y in p["outer"]]
    a, c = K(min(xs) - margin, max(ys) + margin), K(max(xs) + margin, min(ys) - margin)
    box = pcbnew.BOX2I(a, pcbnew.VECTOR2I(c.x - a.x, c.y - a.y)); n = 0
    for fp in b.GetFootprints():
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and box.Intersects(g.GetBoundingBox()):
                g.SetLayer(pcbnew.F_Fab); n += 1
    return n
