#!/usr/bin/env bash
set -euo pipefail
if (( $# < 2 || $# > 3 )) || ! [[ ${3:-90} =~ ^[1-9][0-9]*$ ]]; then
    echo "Uso: $0 directory nome_progetto [righe]" >&2
    exit 2
fi
cd -- "$1"
[[ -f "$2.kicad_pcb" && -f "$2.kicad_sch" ]] || {
    echo "PCB o schema mancante per $2" >&2
    exit 2
}
tmp=$(mktemp -d ./.drc.XXXXXXXX)
trap 'rm -rf -- "$tmp"' EXIT
status=0
kicad-cli pcb drc --severity-all --schematic-parity --refill-zones \
    --exit-code-violations -o "$tmp/DRC.rpt" "$2.kicad_pcb" || status=$?
if [[ ! -s "$tmp/DRC.rpt" ]]; then
    echo "Nessun nuovo report DRC valido" >&2
    exit "$((status == 0 ? 1 : status))"
fi
mv -f "$tmp/DRC.rpt" DRC.rpt
head -n "${3:-90}" DRC.rpt
exit "$status"
