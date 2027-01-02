#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -m unittest -v test_sequenza
python3 banco.py > "$tmp/tempi.csv"
cmp tempi.csv "$tmp/tempi.csv"
bash ../V0.18/check.sh
