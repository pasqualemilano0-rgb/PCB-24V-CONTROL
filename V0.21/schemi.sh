#!/usr/bin/env bash
set -euo pipefail
out=$1
python3 genera.py "$out"
for name in Termica Ramo Protezione; do
    file="$out/$name.kicad_sch"
    kicad-cli sch erc --severity-all --exit-code-violations -o "$out/$name.rpt" "$file"
    kicad-cli sch export bom -o "$out/$name.csv" "$file"
    kicad-cli sch export netlist --format kicadxml -o "$out/$name.xml" "$file"
    base=../V0.16
    if [[ $name == Termica ]]; then base=../V0.11; fi
    kicad-cli sch export netlist --format kicadxml -o "$out/$name-old.xml" "$base/$name.kicad_sch"
done
