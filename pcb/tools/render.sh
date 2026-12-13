#!/bin/bash
# render.sh <pcb> <out.png> [layers] [mirror]
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
L=${3:-"F.Cu,F.Courtyard,F.Fab,Edge.Cuts,User.Drawings,F.Silkscreen"}
T=$(mktemp -d)
$K pcb export pdf --layers "$L" --mode-single $4 --sketch-pads-on-fab-layers -o $T/r.pdf "$1" >/dev/null 2>&1
R=400; f=$(echo "$R/25.4" | bc -l)
# zone 98..152 x 98..132 mm sur la page
X=$(printf %.0f $(echo "98*$f" | bc -l)); Y=$(printf %.0f $(echo "98*$f" | bc -l)); W=$(printf %.0f $(echo "54*$f" | bc -l)); H=$(printf %.0f $(echo "34*$f" | bc -l))
if [ -n "$4" ]; then X=$(printf %.0f $(echo "(297-152)*$f" | bc -l)); fi
pdftoppm -r $R -x $X -y $Y -W $W -H $H -png -singlefile $T/r.pdf "${2%.png}"
