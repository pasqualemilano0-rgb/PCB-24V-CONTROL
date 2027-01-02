#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 genera.py "$tmp/Alimentazione.kicad_sch"
cmp Alimentazione.kicad_sch "$tmp/Alimentazione.kicad_sch"
kicad-cli sch erc --severity-all --exit-code-violations -o "$tmp/ERC.rpt" Alimentazione.kicad_sch
kicad-cli sch export bom -o "$tmp/BOM.csv" Alimentazione.kicad_sch
cmp BOM.csv "$tmp/BOM.csv"
for name in Alimentazione ../V0.7/Termica ../V0.4/LTS_LED_Compensazione; do
    kicad-cli sch export netlist --format kicadxml -o "$tmp/${name##*/}.xml" "$name.kicad_sch"
done
python3 verifica.py "$tmp/Alimentazione.xml" "$tmp/Termica.xml" "$tmp/LTS_LED_Compensazione.xml"
sed 's/ref="D91" pin="1"/ref="D91" pin="2"/' "$tmp/Alimentazione.xml" > "$tmp/mut.xml"
if python3 verifica.py "$tmp/mut.xml" "$tmp/Termica.xml" "$tmp/LTS_LED_Compensazione.xml" 2>"$tmp/err"; then exit 1; fi
grep -q 'ValueError: topologia' "$tmp/err"
echo 'Difetto D91 rilevato'
