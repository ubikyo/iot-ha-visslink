def v_poly(off):
    t = math.tan(math.radians(21.3))
    pts = [(VX - 1.5, VY), (VX + 1.5, VY), (VX + 1.5 + 9 * t, VY + 9), (VX + 2.3253, VY + 9), (VX, VY + 3.0374), (VX - 2.3253, VY + 9), (VX - 1.5 - 9 * t, VY + 9)]
    n = len(pts); area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) / 2
    sgn = 1 if area > 0 else -1          # CCW -> intérieur à gauche
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); nx, ny = -dy / l * sgn, dx / l * sgn
        lines.append(((x0 + nx * off, y0 + ny * off), (dx, dy)))
    out = []
    for i in range(n):
        (p, d), (q, e) = lines[i - 1], lines[i]
        den = d[0] * e[1] - d[1] * e[0]
        tt = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
        out.append((p[0] + d[0] * tt, p[1] + d[1] * tt))
    return out
JACK_PINS = [(36.3, 21.2, 2.2, 4.2), (42.3, 21.2, 2.2, 4.2), (39.3, 25.9, 4.2, 2.2)]
def run(_c):
    c = get_comp("Fond")
    j = pv("jeu"); e = pv("ep")
    s = sketch(c, c.xYConstructionPlane, "Fond - contour")
    rect(s, e + j, e + j, 50 - e - j, 30 - e - j)
    f = extrude(c, profiles_at(s, [(25, 15)]), FO.NewBodyFeatureOperation, "ep_fond", name="Fond - plaque")
    body = f.bodies.item(0); body.name = "Fond"
    fillet(c, edges_where(body, lambda a, b, ed: near(a[0], b[0]) and near(a[1], b[1]) and abs(a[2] - b[2]) > 1), "0.4 mm", "Fond - coins")
    # V mâle (réduit de jeu_V)
    s = sketch(c, c.xYConstructionPlane, "Fond - V")
    poly(s, v_poly(pv("jeu_V")))
    extrude(c, profiles_at(s, [(VX, VY + 1.0)]), FO.JoinFeatureOperation, "haut_V", negative=True, name="Fond - V", bodies=[body])
    # fenêtres optiques
    s = sketch(c, c.xYConstructionPlane, "Fond - fenêtres optiques")
    for p in (IR, PT): circ(s, p[0], p[1], pv("d_trou"))
    extrude(c, profiles_at(s, [IR, PT]), FO.CutFeatureOperation, "ep_fond", name="Fond - fenêtres optiques", bodies=[body])
    # logements côté PCB : optiques CMS (face arrière du PCB), broches du jack, barrette de flash éventuelle
    pi = plane(c, "ep_fond", "Fond - face intérieure")
    s = sketch(c, pi, "Fond - logements")
    for p in (IR, PT): crect(s, p[0], p[1], 3.8, 2.2)
    for (x, y, w, h) in JACK_PINS: crect(s, x, y, w, h)
    rect(s, 28.3, 13.6, 30.9, 26.3)
    extrude(c, profiles_at(s, [(IR[0] + 1.7, IR[1]), (PT[0] + 1.7, PT[1])] + [(x, y) for (x, y, w, h) in JACK_PINS] + [(29.6, 20)]),
            FO.CutFeatureOperation, "2 mm", negative=True, name="Fond - logements", bodies=[body])
    # gorges de clipsage (en face des crans du capot)
    pz = plane(c, "0.6 mm", "Fond - plan gorges")
    s = sketch(c, pz, "Fond - gorges")
    rect(s, 16.5, e + j - 0.1, 33.5, e + j + 0.6); rect(s, 16.5, 30 - e - j - 0.6, 33.5, 30 - e - j + 0.1)
    extrude(c, profiles_at(s, [(25, e + j + 0.3), (25, 30 - e - j - 0.3)]), FO.CutFeatureOperation, "1.2 mm", name="Fond - gorges", bodies=[body])
    y1, y2 = e + j + 0.6, 30 - e - j - 0.6
    ed = edges_where(body, lambda a, b, x: (near(a[1], y1) and near(b[1], y1) or near(a[1], y2) and near(b[1], y2))
                     and (near(a[2], 0.6) and near(b[2], 0.6) or near(a[2], 1.8) and near(b[2], 1.8)) and abs(a[0] - b[0]) > 10)
    print("arêtes gorges:", ed.count)
    chamfer(c, ed, "0.45 mm", "Fond - gorges 45°")
    # léger chanfrein d'entrée sur la pointe du V
    tip = edges_where(body, lambda a, b, x: near(a[2], -pv("haut_V")) and near(b[2], -pv("haut_V")))
    chamfer(c, tip, "0.3 mm", "Fond - V chanfrein d'entrée")
    print("fond OK")
