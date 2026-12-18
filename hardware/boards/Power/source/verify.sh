#!/bin/bash
# Run from the project folder with KiCad 9 tools and libraries on PATH.
set -euo pipefail
unset PYTHONOPTIMIZE
cd "$(dirname "$0")/.."
test "$(kicad-cli version)" = 9.0.8
n=Unda22-Power
mkdir -p checks fabrication
python3 source/layout.py
python3 source/schematic.py
kicad-cli sch erc --severity-all --exit-code-violations -o checks/erc.txt "$n.kicad_sch"
kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors --exit-code-violations -o checks/drc.txt "$n.kicad_pcb"
kicad-cli sch export pdf -o checks/Power.pdf "$n.kicad_sch"
kicad-cli sch export netlist --format kicadxml -o checks/Power.xml "$n.kicad_sch"
kicad-cli pcb export svg --mode-single --page-size-mode 2 --black-and-white -l F.Silkscreen,Edge.Cuts,F.Mask -o checks/Assembly.svg "$n.kicad_pcb"
kicad-cli pcb export gerbers --no-protel-ext --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts -o fabrication/ "$n.kicad_pcb"
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-report --report-path checks/drills.txt -o fabrication/ "$n.kicad_pcb"
kicad-cli pcb export pos --side front --units mm --format csv --smd-only --exclude-dnp -o SMT.csv "$n.kicad_pcb"
kicad-cli pcb export step --force --user-origin 70x70mm -o checks/Power-A1.step "$n.kicad_pcb"
python3 source/verify.py
python3 ../check_handoff.py --write
