#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
bash schemi.sh "$tmp"
python3 modello.py "$tmp"
python3 verifica.py "$tmp"
for file in Alimentazione.kicad_sch Protezione.kicad_sch Alimentazione.csv Protezione.csv cicli.csv reset.csv; do
    cmp "$file" "$tmp/$file"
done
bash ../V0.21/check.sh
