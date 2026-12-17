#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p checks fabrication
python3 source/schematic.py
python3 source/pcb.py
python3 source/fill.py
kicad-cli sch export pdf --exclude-pdf-property-popups -o Unda22-VU-schematic.pdf Unda22-VU.kicad_sch
kicad-cli sch erc --exit-code-violations -o checks/ERC.txt Unda22-VU.kicad_sch
kicad-cli pcb drc --schematic-parity --exit-code-violations -o checks/DRC.txt Unda22-VU.kicad_pcb
kicad-cli pcb export gerbers -o fabrication/ --layers F.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,F.Paste,Edge.Cuts --subtract-soldermask Unda22-VU.kicad_pcb
kicad-cli pcb export drill -o fabrication/ --excellon-separate-th --generate-report --report-path checks/drill.txt Unda22-VU.kicad_pcb
kicad-cli pcb export pdf --layers F.Silkscreen,F.Mask,Edge.Cuts --mode-single --black-and-white -o Unda22-VU-assembly.pdf Unda22-VU.kicad_pcb
