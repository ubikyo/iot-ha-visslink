"""route.py <pcb> <keepout x0,y0,x1,y1 (vue de face)> : zone interdite + classes + export DSN / import SES + plans de masse."""
import sys, os, subprocess, pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_pcb import K, mm
JAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "freerouting", "freerouting-2.1.0.jar")
POWER = ["GND", "+3V3", "VBUS"]
STITCH = []
KEEP_F = []   # vias sous le module autorisés : elles sont recouvertes de vernis (tented)

def rect_zone(b, pts, layerset, rule=True, net=None, name=""):
    z = pcbnew.ZONE(b)
    z.SetLayerSet(layerset)
    sps = pcbnew.SHAPE_POLY_SET(); sps.NewOutline()
    for p in pts:
        v = K(*p); sps.Append(v.x, v.y)
    z.SetOutline(sps)
    if rule:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(net); z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.35))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    if name: z.SetZoneName(name)
    b.Add(z); return z

def both():
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); return ls

def prepare(pcb, keepout):
    b = pcbnew.LoadBoard(pcb)
    x0, y0, x1, y1 = keepout
    rect_zone(b, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], both(), name="Antenne")
    for kz in KEEP_F:
        ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu)
        rect_zone(b, [(kz[0], kz[1]), (kz[2], kz[1]), (kz[2], kz[3]), (kz[0], kz[3])], ls, name="Sous_module")
    ns = b.GetDesignSettings().m_NetSettings
    pc = pcbnew.NETCLASS("Power"); pc.SetTrackWidth(mm(0.4)); pc.SetClearance(mm(0.2)); pc.SetViaDiameter(mm(0.7)); pc.SetViaDrill(mm(0.35))
    ns.SetNetclass("Power", pc)
    for n in POWER: ns.SetNetclassPatternAssignment(n, "Power")
    b.SynchronizeNetsAndNetClasses(True)
    pcbnew.SaveBoard(pcb, b)
    return b

def route(pcb, passes=40):
    b = pcbnew.LoadBoard(pcb)
    dsn = pcb.replace(".kicad_pcb", ".dsn"); ses = pcb.replace(".kicad_pcb", ".ses")
    if os.path.exists(ses): os.remove(ses)
    assert pcbnew.ExportSpecctraDSN(b, dsn)
    cmd = ["java", "-Djava.awt.headless=true", "-jar", JAR, "-de", dsn, "-do", ses, "-mp", str(passes), "--gui.enabled=false"]
    print(" ".join(cmd)); r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    print(r.stdout[-3000:], r.stderr[-2000:])
    assert os.path.exists(ses), "pas de .ses"
    b = pcbnew.LoadBoard(pcb)
    assert pcbnew.ImportSpecctraSES(b, ses)
    pcbnew.SaveBoard(pcb, b)

def cleanup(b):
    """Supprime les morceaux de piste / vias laissés en l'air par l'autorouteur."""
    for _ in range(20):
        b.BuildConnectivity(); conn = b.GetConnectivity(); dead = []
        for t in b.GetTracks():
            try:
                d = conn.TestTrackEndpointDangling(t, False)
            except TypeError:
                d = conn.TestTrackEndpointDangling(t)
            if d: dead.append(t)
        if not dead: break
        for t in dead: b.Remove(t)
    print("nettoyage terminé")

def pours(pcb, board_rect, keepout_x):
    """Plans de masse F.Cu + B.Cu. Contournement d'un plantage du remplisseur KiCad 9 (Python) quand des pistes GND
    existent : on les retire, on remplit, puis on les remet à l'identique (même net, donc sans effet sur l'isolation)."""
    b = pcbnew.LoadBoard(pcb)
    x0, y0, x1, y1 = board_rect
    g = b.FindNet("GND")
    saved = []
    for t in [t for t in b.GetTracks() if t.GetNetname() == "GND"]:
        if t.Type() == pcbnew.PCB_VIA_T:
            p_ = t.GetPosition(); saved.append(("via", (p_.x, p_.y), int(t.GetWidth(pcbnew.F_Cu)), int(t.GetDrillValue())))
        else:
            a_, e_ = t.GetStart(), t.GetEnd(); saved.append(("trk", (a_.x, a_.y), (e_.x, e_.y), int(t.GetWidth()), int(t.GetLayer())))
        b.Remove(t)
    for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
        ls = pcbnew.LSET(); ls.AddLayer(lay)
        rect_zone(b, [(keepout_x, y0), (x1, y0), (x1, y1), (keepout_x, y1)], ls, rule=False, net=g, name="GND")
    for (x, y) in STITCH:
        v = pcbnew.PCB_VIA(b); v.SetPosition(K(x, y)); v.SetDrill(mm(0.3)); v.SetWidth(mm(0.6)); v.SetNet(g); b.Add(v)
    filler = pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
    for it in saved:
        if it[0] == "via":
            v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(*it[1])); v.SetWidth(it[2]); v.SetDrill(it[3]); v.SetNet(g); b.Add(v)
        else:
            t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(*it[1])); t.SetEnd(pcbnew.VECTOR2I(*it[2])); t.SetWidth(it[3]); t.SetLayer(it[4]); t.SetNet(g); b.Add(t)
    pcbnew.SaveBoard(pcb, b)
    print("plans de masse OK")

if __name__ == "__main__":
    pcb, step = sys.argv[1], sys.argv[2]
    if step == "prepare": prepare(pcb, [float(v) for v in sys.argv[3].split(",")])
    elif step == "route": route(pcb, int(sys.argv[3]) if len(sys.argv) > 3 else 40)
    elif step == "cleanup":
        b = pcbnew.LoadBoard(pcb); cleanup(b); pcbnew.SaveBoard(pcb, b)
    elif step == "pours": pours(pcb, [float(v) for v in sys.argv[3].split(",")], float(sys.argv[4]))
