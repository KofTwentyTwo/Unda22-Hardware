#!/usr/bin/env bash
# Regenerate only in a disposable copy with the pinned libraries.
set -euo pipefail
unset PYTHONOPTIMIZE
cd "$(dirname "$0")/.."
mkdir -p checks fabrication simulation
test "$(kicad-cli version)" = 9.0.8
python3 source/layout.py
python3 source/schematic.py
kicad-cli sch erc --severity-all --exit-code-violations -o checks/ERC.txt Core-A.kicad_sch
kicad-cli pcb drc --severity-all --all-track-errors --exit-code-violations --schematic-parity -o checks/DRC.txt Core-A.kicad_pcb
kicad-cli sch export pdf -o Core-A.pdf Core-A.kicad_sch
kicad-cli sch export netlist --format kicadxml -o checks/Connectivity.xml Core-A.kicad_sch
kicad-cli pcb export pdf --black-and-white -l F.Silkscreen,F.Mask,Edge.Cuts --mode-single -o checks/Assembly.pdf Core-A.kicad_pcb
kicad-cli pcb export gerbers --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts,F.Paste -o fabrication/ Core-A.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --generate-report --report-path checks/Drills.txt -o fabrication/ Core-A.kicad_pcb
kicad-cli pcb export pos --side front --units mm --format csv --smd-only --exclude-dnp -o SMT.csv Core-A.kicad_pcb
kicad-cli pcb export step --force --user-origin 100x65mm -o checks/Core-A.step Core-A.kicad_pcb
python3 source/verify.py
python3 source/simulate.py
python3 ../check_handoff.py --write
