#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
sch=LTS_LED_Compensazione.kicad_sch
python3 gen_comp_sch.py "$tmp/$sch"
cmp "$sch" "$tmp/$sch"
kicad-cli sch erc --severity-all --exit-code-violations -o "$tmp/ERC.rpt" "$sch"
kicad-cli sch export netlist --format kicadxml -o "$tmp/net.xml" "$sch"
kicad-cli sch export bom -o "$tmp/BOM.csv" "$sch"
cmp BOM.csv "$tmp/BOM.csv"
python3 verifica.py "$tmp/net.xml"
python3 -m unittest -v test_supervisore
