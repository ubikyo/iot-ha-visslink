#!/bin/bash
# Reconstruit le PCB du projet 1 de A à Z : placement -> zones -> routage -> plans de masse -> DRC
set -e
cd "$(dirname "$0")"
P=".."; B="$P/Optolink_ESP12S"; KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
F='Fontconfig|assert'
python3 gen_sch.py p1_netlist "$B.kicad_sch" Optolink_ESP12S "Tête Optolink Viessmann - ESP-12S USB-C" 1.0 2026-11-20 >/dev/null
python3 -c "import json;f='$B.kicad_pro';d=json.load(open(f));d['sheets']=[[open('$B.kicad_sch.rootuuid').read().strip(),'Root']];json.dump(d,open(f,'w'),indent=2)"
$KP gen_pcb.py p1_netlist p1_place "$B.kicad_pcb" "$B.kicad_sch" 2>&1 | grep -v -E "$F" || true
$KP route.py "$B.kicad_pcb" prepare 40.6,9.8,48.2,28.2 2>&1 | grep -v -E "$F" || true
$KP route.py "$B.kicad_pcb" route ${PASSES:-60} 2>&1 | grep -E 'routed|unrouted|"total_count"|incomplete' | head -8 || true
python3 cleanup.py "$B.kicad_pcb"
$KP route.py "$B.kicad_pcb" pours 1.8,1.8,48.2,28.2 1.8 2>&1 | grep -v -E "$F" || true
cd "$P"; /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc --schematic-parity -o drc.txt Optolink_ESP12S.kicad_pcb >/dev/null 2>&1 || true
grep -E '^\*\*|^\[' drc.txt | sort | uniq -c
