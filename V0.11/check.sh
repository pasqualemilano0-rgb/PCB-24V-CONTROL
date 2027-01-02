#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 genera.py "$tmp/Termica.kicad_sch"
cmp Termica.kicad_sch "$tmp/Termica.kicad_sch"
kicad-cli sch erc --severity-all --exit-code-violations -o "$tmp/erc.rpt" Termica.kicad_sch
kicad-cli sch export bom -o "$tmp/bom.csv" Termica.kicad_sch
cmp BOM.csv "$tmp/bom.csv"
for name in Termica ../V0.9/Alimentazione ../V0.4/LTS_LED_Compensazione; do
    kicad-cli sch export netlist --format kicadxml -o "$tmp/${name##*/}.xml" "$name.kicad_sch"
done
python3 verifica.py "$tmp/Termica.xml" "$tmp/LTS_LED_Compensazione.xml" "$tmp/Alimentazione.xml"
python3 -m unittest -v test_collaudo
python3 collaudo.py > "$tmp/tempi.csv"
cmp tempi.csv "$tmp/tempi.csv"
