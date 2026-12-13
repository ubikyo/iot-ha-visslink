"""Construit le PCB (KiCad 9, pcbnew) à partir du netlist + table de placement.
Coordonnées de placement = vue de face (x à droite, y vers le haut, origine = coin bas-gauche EXTÉRIEUR du boîtier)."""
import importlib, sys, os, re
import pcbnew
FPDIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
OX, OY = 100.0, 130.0          # (x=0,y=0) vue de face -> (100,130) KiCad
def K(x, y): return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY - y))
def mm(v): return pcbnew.FromMM(v)

def build(netmod, placemod, out_pcb, sch_file):
    nm = importlib.import_module(netmod); pm = importlib.import_module(placemod)
    root = open(sch_file + ".rootuuid").read().strip()
    # uuid des symboles dans le schéma (pour la parité schéma/PCB)
    sch = open(sch_file).read()
    symuuid = {}
    for m in re.finditer(r'\(symbol\s*\(lib_id "[^"]+"\)(.*?)\(instances', sch, re.S):
        body = m.group(1)
        u = re.search(r'\(uuid "([^"]+)"\)', body).group(1)
        ref = re.search(r'\(property "Reference" "([^"]+)"', body).group(1)
        symuuid[ref] = u
    b = pcbnew.BOARD()
    b.SetCopperLayerCount(2)
    ds = b.GetDesignSettings()
    ds.m_TrackMinWidth = mm(0.15); ds.m_MinClearance = mm(0.15); ds.m_ViasMinSize = mm(0.5); ds.m_MinThroughDrill = mm(0.3)
    ds.m_CopperEdgeClearance = mm(0.25); ds.m_HoleClearance = mm(0.25); ds.m_HoleToHoleMin = mm(0.25)
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(0.25)); nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))
    nets = {}
    def net(n):
        if n not in nets:
            ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
        return nets[n]
    # contour
    x0, y0, x1, y1, rc = pm.BOARD
    def seg(a, c):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(K(*a)); s.SetEnd(K(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
    import math
    def arc(st, mid, en):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(K(*st), K(*mid), K(*en)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
    seg((x0 + rc, y0), (x1 - rc, y0)); seg((x1, y0 + rc), (x1, y1 - rc)); seg((x1 - rc, y1), (x0 + rc, y1))
    tab = getattr(pm, "TAB", None)
    if tab:   # languette sur le bord gauche (passe dans la paroi sous le connecteur)
        tx, ty, hw = tab
        seg((x0, y1 - rc), (x0, ty + hw)); seg((x0, ty + hw), (tx, ty + hw)); seg((tx, ty + hw), (tx, ty - hw)); seg((tx, ty - hw), (x0, ty - hw)); seg((x0, ty - hw), (x0, y0 + rc))
    else:
        seg((x0, y1 - rc), (x0, y0 + rc))
    d = rc * (1 - math.sqrt(0.5))
    arc((x1 - rc, y0), (x1 - d, y0 + d), (x1, y0 + rc)); arc((x1, y1 - rc), (x1 - d, y1 - d), (x1 - rc, y1))
    arc((x0 + rc, y1), (x0 + d, y1 - d), (x0, y1 - rc)); arc((x0, y0 + rc), (x0 + d, y0 + d), (x0 + rc, y0))
    # repères mécaniques (User.Drawings) : contour boîtier, V (face arrière), puits de lumière
    def poly(pts, layer=pcbnew.Dwgs_User):
        for a_, c_ in zip(pts, pts[1:] + pts[:1]):
            s_ = pcbnew.PCB_SHAPE(b); s_.SetShape(pcbnew.SHAPE_T_SEGMENT); s_.SetStart(K(*a_)); s_.SetEnd(K(*c_)); s_.SetLayer(layer); s_.SetWidth(mm(0.1)); b.Add(s_)
    def circ(c, r_, layer=pcbnew.Dwgs_User):
        s_ = pcbnew.PCB_SHAPE(b); s_.SetShape(pcbnew.SHAPE_T_CIRCLE); s_.SetCenter(K(*c)); s_.SetEnd(K(c[0] + r_, c[1])); s_.SetLayer(layer); s_.SetWidth(mm(0.1)); b.Add(s_)
    for item in getattr(pm, "MECH", []):
        if item[0] == "poly": poly(item[1])
        elif item[0] == "circle": circ(item[1], item[2])
        elif item[0] == "logo":
            import logo_kicad; logo_kicad.add_logo(b, os.path.join(os.path.dirname(out_pcb), item[1]))
    parts = {p[0]: p for p in nm.PARTS}
    for ref, (x, y, rot) in pm.PLACE.items():
        _, lib_id, value, fpid, lcsc, _, conn = parts[ref][:7]
        opts = parts[ref][7] if len(parts[ref]) > 7 else {}
        lib, name = fpid.split(":")
        fpdir = os.path.join(os.path.dirname(out_pcb), lib + ".pretty") if lib == "Optolink" else os.path.join(FPDIR, lib + ".pretty")
        fp = pcbnew.FootprintLoad(fpdir, name)
        fp.SetReference(ref); fp.SetValue(value)
        fp.Reference().SetVisible(ref in nm.BOTTOM); fp.Value().SetVisible(False)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        b.Add(fp)
        fp.SetPosition(K(x, y))
        fp.SetOrientationDegrees(rot)
        if ref in nm.BOTTOM:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        # sérigraphie qui dépasserait du PCB -> couche Fab
        bx = pcbnew.BOX2I(K(x0, y1), pcbnew.VECTOR2I(mm(x1 - x0), mm(y1 - y0)))
        for g in fp.GraphicalItems():
            if g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and not bx.Contains(g.GetBoundingBox()):
                g.SetLayer(pcbnew.F_Fab if g.GetLayer() == pcbnew.F_SilkS else pcbnew.B_Fab)
        if opts.get("dnp"):
            fp.SetDNP(True)
        if lcsc:
            f = pcbnew.PCB_FIELD(fp, fp.GetNextFieldId() if hasattr(fp, "GetNextFieldId") else 100, "LCSC"); f.SetText(lcsc); f.SetVisible(False); f.SetLayer(fp.GetLayer() if False else pcbnew.F_Fab); fp.AddField(f)
        if ref in symuuid:
            fp.SetPath(pcbnew.KIID_PATH("/" + root + "/" + symuuid[ref]))
            fp.SetSheetname("Root"); fp.SetSheetfile(os.path.basename(sch_file))
        pinname = {}
        try:
            import kicadlib; kicadlib.PROJLIB["Optolink"] = os.path.join(os.path.dirname(out_pcb), "Optolink.kicad_sym")
            from kicadlib import get_symbol, pins as _pins
            l_, n_ = lib_id.split(":"); pinname = {p[0]: p[1] for p in _pins(get_symbol(l_, n_))}
        except Exception: pass
        for pad in fp.Pads():
            num = pad.GetNumber()
            if not num: continue
            n = conn.get(num)
            if n: pad.SetNet(net(n if n in nm.POWER_NETS else "/" + n))
            elif num in conn:
                pn = pinname.get(num, num)
                pad.SetNet(net("unconnected-(%s-Pad%s)" % (ref, num) if pn in ("~", "") else "unconnected-(%s-%s-Pad%s)" % (ref, pn, num)))
    for item in getattr(pm, "MECH", []):
        if item[0] == "logo":
            import logo_kicad; logo_kicad.clear_silk_under_logo(b, os.path.join(os.path.dirname(out_pcb), item[1]))
    b.BuildConnectivity()
    pcbnew.SaveBoard(out_pcb, b)
    return b

if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(__file__))
    build(*sys.argv[1:5]); print("PCB écrit")
