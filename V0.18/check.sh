#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 genera.py "$tmp/Fotovoltaico.kicad_sch"
file="$tmp/Fotovoltaico.kicad_sch"
kicad-cli sch erc --severity-all --exit-code-violations -o "$tmp/ERC.rpt" "$file"
kicad-cli sch export bom -o "$tmp/BOM.csv" "$file"
kicad-cli sch export netlist --format kicadxml -o "$tmp/net.xml" "$file"
python3 prova.py "$tmp/net.xml" > "$tmp/prove.csv"
for f in Fotovoltaico.kicad_sch BOM.csv prove.csv; do cmp "$tmp/$f" "$f"; done
python3 tempi.py "$tmp/prove.csv" > "$tmp/tempi.csv"
cmp tempi.csv "$tmp/tempi.csv"
bash ../V0.17/check.sh
