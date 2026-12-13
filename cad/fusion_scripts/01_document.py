import adsk.core, adsk.fusion
P = [  # nom, valeur, commentaire
 ("longueur", "50 mm", "Longueur extérieure (horizontale)"), ("largeur", "30 mm", "Largeur extérieure (verticale)"),
 ("profondeur", "19 mm", "Profondeur hors V (face chaudière -> face avant)"), ("ep", "1.6 mm", "Épaisseur des parois"),
 ("ep_av", "1.6 mm", "Épaisseur de la face avant"), ("ep_fond", "2.4 mm", "Épaisseur du fond (plaque côté chaudière)"),
 ("jeu", "0.15 mm", "Jeu fond / capot (par côté)"), ("pcb_ep", "1.6 mm", "Épaisseur PCB"),
 ("haut_V", "7 mm", "Hauteur du V mâle"), ("jeu_V", "0.1 mm", "Retrait du V (par côté) pour l'emboîtement"),
 ("R_ext", "2 mm", "Rayon des arêtes verticales"), ("d_trou", "3.3 mm", "Ø fenêtres optiques (face chaudière)"),
 ("d_led", "3 mm", "Ø puits de lumière LED d'état"), ("d_tube", "4.6 mm", "Ø extérieur des puits"),
]
def run(_c):
    app = adsk.core.Application.get()
    doc = app.activeDocument
    if not doc or doc.isSaved or doc.name != "Sans nom":
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    d = adsk.fusion.Design.cast(app.activeProduct)
    d.designType = adsk.fusion.DesignTypes.ParametricDesignType
    d.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    for old in ("Lb", "Hb", "Tf"):
        p = d.userParameters.itemByName(old)
        if p: p.deleteMe()
    bad = []
    for n, v, c in P:
        if d.userParameters.itemByName(n): continue
        try: d.userParameters.add(n, adsk.core.ValueInput.createByString(v), "mm", c)
        except Exception as e: bad.append(n)
    if bad:
        print("noms refusés:", bad); return
    proj = [p for p in app.data.dataProjects if p.name == "Perso"][0]
    folder = proj.rootFolder.dataFolders.itemByName("IOT")
    doc.saveAs("Boîtier Optolink ESP-12S", folder, "Tête Optolink Viessmann (projet 1) - capot + fond clipsables", "")
    print("doc", doc.name, "params", d.userParameters.count)
