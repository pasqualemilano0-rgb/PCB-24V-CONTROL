#!/bin/bash
cd "$1"; kicad-cli pcb drc --severity-all --schematic-parity --refill-zones -o DRC.rpt "$2.kicad_pcb"; grep -vE '^\s*$' DRC.rpt | sed 1,3d | head -${3:-90}
