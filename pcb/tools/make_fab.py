"""Fichiers de fabrication JLCPCB : Gerbers + perçage (zip), BOM et CPL au format JLC, schéma PDF, rendus 3D, STEP."""
import csv, os, subprocess, sys, shutil, zipfile, glob
from sexp import parse, find, find1
K = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
proj_dir, name = sys.argv[1], sys.argv[2]
pcb = os.path.join(proj_dir, name + ".kicad_pcb"); sch = os.path.join(proj_dir, name + ".kicad_sch")
fab = os.path.join(proj_dir, "fabrication"); docs = os.path.join(proj_dir, "docs"); gdir = os.path.join(fab, "gerbers")
# ne vide que les Gerbers : les listes LCSC_*.csv (quantités choisies à la main) sont conservées
shutil.rmtree(gdir, ignore_errors=True); os.makedirs(gdir); os.makedirs(docs, exist_ok=True)
def run(*a): subprocess.run([K] + list(a), check=True, capture_output=True)
run("pcb", "export", "gerbers", "-o", gdir + "/", "--layers", "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts", "--no-x2", "--subtract-soldermask", pcb)
run("pcb", "export", "drill", "-o", gdir + "/", "--format", "excellon", "--drill-origin", "absolute", "--excellon-units", "mm", "--generate-map", "--map-format", "gerberx2", pcb)
z = os.path.join(fab, name + "_gerbers_JLCPCB.zip")
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(gdir + "/*")): zf.write(f, os.path.basename(f))
# --- BOM / CPL depuis le PCB
doc = parse(open(pcb).read())[0]
rows = []
for fp in find(doc, "footprint"):
    props = {p[1]: p[2] for p in find(fp, "property")}
    attr = find1(fp, "attr"); dnp = bool(attr and "dnp" in [str(a) for a in attr[1:]])
    at = find1(fp, "at"); layer = find1(fp, "layer")[1]
    rows.append(dict(ref=props["Reference"], val=props["Value"], fp=fp[1].split(":")[-1], lcsc=props.get("LCSC", ""), dnp=dnp,
                     x=float(at[1]), y=float(at[2]), rot=float(at[3]) if len(at) > 3 else 0.0, side="Bottom" if layer.startswith("B.") else "Top",
                     tht=bool(attr and "through_hole" in [str(a) for a in attr[1:]])))
rows.sort(key=lambda r: (r["ref"][0], int("".join(c for c in r["ref"] if c.isdigit()) or 0)))
HAND = {"D1", "Q1"}  # soudés à la main (face arrière) : hors assemblage JLC
groups = {}
for r in rows:
    if r["dnp"] or r["ref"] in HAND: continue
    groups.setdefault((r["val"], r["fp"], r["lcsc"]), []).append(r["ref"])
with open(os.path.join(fab, "BOM_JLCPCB.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for (v, fpn, l), refs in groups.items(): w.writerow([v, ",".join(refs), fpn, l])
# origine = coin bas-gauche du PCB (1,8 ; 1,8 vue de face -> 101,8 ; 128,2 KiCad)
OX, OY = 101.8, 128.2
with open(os.path.join(fab, "CPL_JLCPCB.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for r in rows:
        if r["dnp"] or r["ref"] in HAND: continue
        w.writerow([r["ref"], "%.3fmm" % (r["x"] - OX), "%.3fmm" % (OY - r["y"]), r["side"], "%g" % (r["rot"] % 360)])
with open(os.path.join(fab, "BOM_complete.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Repère", "Valeur", "Empreinte", "LCSC", "Face", "Monté"])
    for r in rows: w.writerow([r["ref"], r["val"], r["fp"], r["lcsc"], "arrière (chaudière)" if r["side"] == "Bottom" else "avant", "non (DNP)" if r["dnp"] else ("main" if r["ref"] in HAND else "JLC")])
# --- docs
run("sch", "export", "pdf", "-o", os.path.join(docs, "schema.pdf"), sch)
run("pcb", "export", "pdf", "--layers", "F.Cu,F.Silkscreen,F.Fab,Edge.Cuts,User.Drawings", "--mode-single", "--include-border-title", "-o", os.path.join(docs, "pcb_face_avant.pdf"), pcb)
run("pcb", "export", "pdf", "--layers", "B.Cu,B.Silkscreen,B.Fab,Edge.Cuts,User.Drawings", "--mode-single", "--mirror", "--include-border-title", "-o", os.path.join(docs, "pcb_face_chaudiere.pdf"), pcb)
run("pcb", "export", "step", "--subst-models", "--no-dnp", "--force", "-o", os.path.join(docs, name + ".step"), pcb)
for side, fn in (("top", "rendu_3D_face_avant.png"), ("bottom", "rendu_3D_face_chaudiere.png")):
    run("pcb", "render", "--side", side, "--width", "1600", "--height", "1000", "--quality", "high", "-o", os.path.join(docs, fn), pcb)
run("pcb", "render", "--side", "top", "--rotate", "315,0,25", "--width", "1600", "--height", "1100", "--quality", "high", "-o", os.path.join(docs, "rendu_3D_iso.png"), pcb)
run("pcb", "drc", "--schematic-parity", "-o", os.path.join(docs, "rapport_DRC.txt"), pcb)
run("sch", "erc", "-o", os.path.join(docs, "rapport_ERC.txt"), sch)
print(open(os.path.join(fab, "BOM_JLCPCB.csv")).read()); print(open(os.path.join(fab, "CPL_JLCPCB.csv")).read()); print(sorted(os.listdir(gdir)))
