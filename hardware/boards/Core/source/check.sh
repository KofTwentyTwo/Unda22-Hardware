#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
python3 source/schematic.py
kicad-cli sch erc --exit-code-violations -o checks/ERC.txt Core-A.kicad_sch
kicad-cli pcb drc --exit-code-violations --schematic-parity -o checks/DRC.txt Core-A.kicad_pcb
kicad-cli sch export pdf -o Core-A.pdf Core-A.kicad_sch
kicad-cli sch export netlist --format kicadxml -o checks/Connectivity.xml Core-A.kicad_sch
kicad-cli pcb export pdf --black-and-white -l F.Silkscreen,F.Mask,Edge.Cuts --mode-single -o checks/Assembly.pdf Core-A.kicad_pcb
kicad-cli pcb export gerbers --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts,F.Paste -o fabrication/ Core-A.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --generate-report --report-path checks/Drills.txt -o fabrication/ Core-A.kicad_pcb
cat checks/ERC.txt checks/DRC.txt
