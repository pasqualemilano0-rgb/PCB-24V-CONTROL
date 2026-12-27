#!/bin/bash
# uso: build_sch.sh <gen.py> <dir> <nome>
set -e; D=$(realpath "$2"); cd "$(dirname "$0")"; python3 "$1" "$D/$3.kicad_sch"; cd "$D"
kicad-cli sch upgrade "$3.kicad_sch" >/dev/null
kicad-cli sch erc --severity-all -o ERC.rpt "$3.kicad_sch"
kicad-cli sch export netlist --format kicadxml -o Netlist.xml "$3.kicad_sch" >/dev/null
kicad-cli sch export pdf -o Schema.pdf "$3.kicad_sch" >/dev/null
