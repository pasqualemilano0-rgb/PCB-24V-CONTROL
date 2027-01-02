#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 genera.py "$tmp/Protezione.kicad_sch"
cmp Protezione.kicad_sch "$tmp/Protezione.kicad_sch"
kicad-cli sch erc --severity-all --exit-code-violations -o "$tmp/erc.rpt" Protezione.kicad_sch
kicad-cli sch export bom -o "$tmp/bom.csv" Protezione.kicad_sch
cmp BOM.csv "$tmp/bom.csv"
kicad-cli sch export netlist --format kicadxml -o "$tmp/net.xml" Protezione.kicad_sch
python3 protezione.py "$tmp/net.xml" > "$tmp/risultati.csv"
cmp risultati.csv "$tmp/risultati.csv"
bash ../V0.14/check.sh
