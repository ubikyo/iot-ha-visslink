# Vue de face. Boîtier extérieur 50 x 30. PCB = intérieur des parois (1,6) - jeu 0,2.
BOARD = (1.8, 1.8, 48.2, 28.2, 1.0)
IR = (30.10, 7.10); PT = (44.60, 7.10)          # optiques (face arrière) = LED d'état (face avant)
PLACE = {
 "U1": (35.95, 19.0, 270),    # ESP-12S, antenne à DROITE (au-dessus des optiques)
 "J1": (5.2, 15.0, 270),      # USB-C CMS, embouchure à GAUCHE au ras de l'intérieur de la paroi (x = 1,75), centré dans la largeur
 "R1": (10.2, 16.8, 90), "R2": (10.2, 13.2, 90),
 "U2": (9.6, 23.6, 0), "C1": (4.2, 25.2, 90),
 "J2": (12.8, 20.08, 0),      # pastilles de flash (1 = GPIO0 en haut)
 "C2": (20.8, 26.0, 90),      # 10 µF au pied du module
 "R7": (18.6, 12.5, 90), "R8": (20.6, 12.5, 90),
 "D3": (IR[0], IR[1], 0), "D1": (IR[0], IR[1], 0),
 "D2": (PT[0], PT[1], 0), "Q1": (PT[0], PT[1], 0),
 "R6": (30.1, 2.75, 0), "R3": (34.4, 7.1, 90),
 "R5": (44.6, 2.75, 0), "R4": (40.3, 7.1, 90),
}
TAB = None   # PCB rectangulaire, USB-C entièrement sur la carte
ANTENNA = (40.6, 9.8, 48.2, 28.2)   # zone sans cuivre sous / autour de l'antenne
VX, VY = 37.35, 4.60   # axe du V, bas du V (vue de face)
def _v():
    import math
    t = math.tan(math.radians(21.3))
    return [(VX - 1.5, VY), (VX - 1.5 - 9 * t, VY + 9), (VX - 2.3253, VY + 9), (VX, VY + 3.0374), (VX + 2.3253, VY + 9), (VX + 1.5 + 9 * t, VY + 9), (VX + 1.5, VY)]
MECH = [("poly", [(0, 0), (50, 0), (50, 30), (0, 30)]), ("poly", _v()),
        ("circle", IR, 1.5), ("circle", PT, 1.5), ("circle", IR, 2.3), ("circle", PT, 2.3),
        ("logo", "logo/Seri1_silk.json")]   # logo Seri1 (sérigraphie face avant), coin bas-gauche à 2 mm des bords du PCB
