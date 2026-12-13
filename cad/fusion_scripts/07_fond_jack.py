JACK_PINS = [(36.3, 21.2, 2.2, 4.2), (42.3, 21.2, 2.2, 4.2), (39.3, 25.9, 4.2, 2.2)]
def run(_c):
    c = get_comp("Fond"); body = c.bRepBodies.itemByName("Fond")
    s = sketch(c, c.xYConstructionPlane, "Fond - passages broches jack")
    for (x, y, w, h) in JACK_PINS: crect(s, x, y, w, h)
    extrude(c, profiles_at(s, [(x, y) for (x, y, w, h) in JACK_PINS]), FO.CutFeatureOperation, "ep_fond", name="Fond - passages broches jack", bodies=[body])
    print("ok")
