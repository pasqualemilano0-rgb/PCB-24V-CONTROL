#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m unittest -v test_energia
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
python3 energia.py > "$tmp"
cmp scenari.csv "$tmp"
