#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
bash schemi.sh "$tmp"
python3 verifica.py "$tmp"
python3 -m unittest -v test_pausa
python3 bilancio.py "$tmp"
python3 alimentazione.py > "$tmp/conversione.csv"
for file in conversione.csv Termica.kicad_sch Protezione.kicad_sch Ramo.kicad_sch Termica.csv Protezione.csv Ramo.csv bilancio.csv intervalli.csv; do
    cmp "$file" "$tmp/$file"
done
bash ../V0.20/check.sh
