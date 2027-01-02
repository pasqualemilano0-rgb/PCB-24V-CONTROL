#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(cd ../V0.12 && python3 -m unittest -v test_avvio)
(cd ../V0.13 && python3 -m unittest -v test_consumo && python3 consumo.py > "$tmp/bilancio.csv")
cmp ../V0.13/bilancio.csv "$tmp/bilancio.csv"
python3 -m unittest -v test_guasti
python3 guasti.py > "$tmp/termici.csv"
cmp termici.csv "$tmp/termici.csv"
