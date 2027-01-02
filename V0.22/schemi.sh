#!/usr/bin/env bash
set -euo pipefail
out=$1
python3 genera.py "$out/Alimentazione.kicad_sch"
for name in Alimentazione Protezione; do
    file="$out/$name.kicad_sch"
    kicad-cli sch erc --severity-all --exit-code-violations -o "$out/$name.rpt" "$file"
    kicad-cli sch export bom -o "$out/$name.csv" "$file"
    kicad-cli sch export netlist --format kicadxml -o "$out/$name.xml" "$file"
done
kicad-cli sch export netlist --format kicadxml -o "$out/precedente.xml" ../V0.21/Protezione.kicad_sch
