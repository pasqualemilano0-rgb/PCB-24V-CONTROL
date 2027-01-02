#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 genera.py "$tmp/Protezione.kicad_sch"
python3 ramo.py "$tmp/Ramo.kicad_sch"
for name in Protezione Ramo; do
    file="$tmp/$name.kicad_sch"
    kicad-cli sch erc --severity-all --exit-code-violations -o "$tmp/$name.rpt" "$file"
    kicad-cli sch export bom -o "$tmp/$name.csv" "$file"
    for ext in kicad_sch csv; do
        if [[ ${1:-} == --generate ]]; then cp "$tmp/$name.$ext" .; else cmp "$name.$ext" "$tmp/$name.$ext"; fi
    done
    kicad-cli sch export netlist --format kicadxml -o "$tmp/$name.xml" "$file"
done
kicad-cli sch export netlist --format kicadxml -o "$tmp/Termica.xml" ../V0.11/Termica.kicad_sch
python3 verifica.py "$tmp" > "$tmp/pausa.csv"
if [[ ${1:-} == --generate ]]; then cp "$tmp/pausa.csv" .; else cmp pausa.csv "$tmp/pausa.csv"; fi
bash ../V0.15/check.sh
