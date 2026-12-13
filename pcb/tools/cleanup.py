"""Supprime les bouts de piste / vias en l'air laissés par l'autorouteur (sans l'API Python de KiCad).
Boucle : DRC JSON (kicad-cli) -> uuid des éléments 'track_dangling' / 'via_dangling' -> suppression dans le fichier."""
import json, subprocess, sys, tempfile, os
from sexp import parse, dump, find1
KCLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
pcb = sys.argv[1]
for it in range(15):
    out = tempfile.mktemp(suffix=".json")
    subprocess.run([KCLI, "pcb", "drc", "--format", "json", "-o", out, pcb], capture_output=True)
    d = json.load(open(out)); os.remove(out)
    bad = {i["uuid"] for v in d["violations"] if v["type"] in ("track_dangling", "via_dangling") for i in v["items"]}
    if not bad: break
    doc = parse(open(pcb).read())[0]
    keep = [c for c in doc if not (isinstance(c, list) and c and c[0] in ("segment", "via", "arc") and find1(c, "uuid") and find1(c, "uuid")[1] in bad)]
    print("passe %d : %d élément(s) supprimé(s)" % (it + 1, len(doc) - len(keep)))
    open(pcb, "w").write(dump(keep) + "\n")
