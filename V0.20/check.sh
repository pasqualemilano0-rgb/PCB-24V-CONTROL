#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -m unittest -v test_riserva
python3 riserva.py "$tmp"
cmp matrice.csv "$tmp/matrice.csv"
cmp sintesi.csv "$tmp/sintesi.csv"
bash ../V0.19/check.sh
