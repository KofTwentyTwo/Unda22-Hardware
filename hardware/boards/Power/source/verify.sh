#!/bin/bash
# Run from the project folder with KiCad 9 tools and libraries on PATH.
set -eu
n=Unda22-Power
mkdir -p checks fabrication
kicad-cli sch erc --exit-code-violations -o checks/erc.txt "$n.kicad_sch"
kicad-cli pcb drc --schematic-parity --all-track-errors --exit-code-violations -o checks/drc.txt "$n.kicad_pcb"
kicad-cli sch export pdf -o checks/Power.pdf "$n.kicad_sch"
kicad-cli sch export netlist --format kicadxml -o checks/Power.xml "$n.kicad_sch"
kicad-cli pcb export svg --mode-single --page-size-mode 2 --black-and-white -l F.Silkscreen,Edge.Cuts,F.Mask -o checks/Assembly.svg "$n.kicad_pcb"
kicad-cli pcb export gerbers --no-protel-ext --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts -o fabrication/ "$n.kicad_pcb"
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-report --report-path checks/drills.txt -o fabrication/ "$n.kicad_pcb"
python3 source/verify.py
