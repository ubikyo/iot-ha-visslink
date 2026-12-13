"""Bibliothèque projet 'Optolink' : symbole + empreinte ESP-12S (dérivés de ESP-12F / ESP-12E de KiCad)."""
import copy, os, re, sys
from sexp import parse, dump, find, find1, Sym as S
from kicadlib import get_symbol
out = sys.argv[1]
os.makedirs(os.path.join(out, "Optolink.pretty"), exist_ok=True)
REN = {str(15 + i): str(9 + i) for i in range(8)}   # 15..22 -> 9..16
DROP = {str(i) for i in range(9, 15)}
# --- symbole
s = get_symbol("RF_Module", "ESP-12F"); s[1] = "ESP-12S"
for sub in find(s, "symbol"):
    sub[1] = sub[1].replace("ESP-12F", "ESP-12S")
    keep = []
    for c in sub:
        if isinstance(c, list) and c and c[0] == "pin":
            num = find1(c, "number")
            if num[1] in DROP: continue
            if num[1] in REN: num[1] = REN[num[1]]
        keep.append(c)
    sub[:] = keep
for p in find(s, "property"):
    if p[1] == "Footprint": p[2] = "Optolink:ESP-12S"
    if p[1] == "Value": p[2] = "ESP-12S"
    if p[1] == "Description": p[2] = "Module Wi-Fi Ai-Thinker ESP-12S (ESP8266), résistances de rappel EN/RST/GPIO0/GPIO2/GPIO15 intégrées"
    if p[1] == "Datasheet": p[2] = "https://docs.ai-thinker.com/_media/esp-12s_specification_v1.0.pdf"
lib = [S("kicad_symbol_lib"), [S("version"), 20241209], [S("generator"), "kicad_symbol_editor"], [S("generator_version"), "9.0"], s]
open(os.path.join(out, "Optolink.kicad_sym"), "w").write(dump(lib) + "\n")
# --- empreinte
src = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/RF_Module.pretty/ESP-12E.kicad_mod"
fp = parse(open(src).read())[0]
fp[1] = "ESP-12S"
keep = []
for c in fp:
    if isinstance(c, list) and c and c[0] == "pad":
        if c[1] in DROP: continue
        if c[1] in REN: c[1] = REN[c[1]]
    keep.append(c)
fp[:] = keep
for p in find(fp, "property"):
    if p[1] == "Value": p[2] = "ESP-12S"
    if p[1] == "Description": p[2] = "Ai-Thinker ESP-12S, 16 pastilles demi-trou, pas 2 mm, sans la rangée SPI"
open(os.path.join(out, "Optolink.pretty", "ESP-12S.kicad_mod"), "w").write(dump(fp) + "\n")
open(os.path.join(out, "sym-lib-table"), "w").write('(sym_lib_table\n  (version 7)\n  (lib (name "Optolink")(type "KiCad")(uri "${KIPRJMOD}/Optolink.kicad_sym")(options "")(descr "Bibliothèque projet"))\n)\n')
open(os.path.join(out, "fp-lib-table"), "w").write('(fp_lib_table\n  (version 7)\n  (lib (name "Optolink")(type "KiCad")(uri "${KIPRJMOD}/Optolink.pretty")(options "")(descr "Empreintes projet"))\n)\n')
print("lib ok")
