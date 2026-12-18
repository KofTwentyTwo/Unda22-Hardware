#!/usr/bin/env bash
# Run in a disposable copy of hardware/boards containing VU and check_handoff.py.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p checks fabrication
export PYTHONDONTWRITEBYTECODE=1
kicad-cli version
python3 -c 'import pcbnew, gerbonara'
if command -v pdftoppm >/dev/null; then
    raster=pdftoppm
else
    raster=pdftoppm.exe
    command -v "$raster" >/dev/null
fi
python3 source/route.py
python3 source/schematic.py
python3 source/pcb.py
python3 source/fill.py
kicad-cli sch erc --severity-all --exit-code-violations -o checks/ERC.txt Unda22-VU.kicad_sch
kicad-cli pcb drc --severity-all --schematic-parity --exit-code-violations -o checks/DRC.txt Unda22-VU.kicad_pcb
kicad-cli sch export netlist --format kicadxml -o checks/connectivity.xml Unda22-VU.kicad_sch
kicad-cli sch export pdf --exclude-pdf-property-popups -o Unda22-VU-schematic.pdf Unda22-VU.kicad_sch
kicad-cli pcb export gerbers -o fabrication/ --layers F.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,F.Paste,Edge.Cuts --subtract-soldermask Unda22-VU.kicad_pcb
kicad-cli pcb export drill -o fabrication/ --excellon-separate-th --generate-report --report-path checks/drill.txt Unda22-VU.kicad_pcb
kicad-cli pcb export pdf --layers F.Silkscreen,F.Mask,Edge.Cuts --mode-single --black-and-white -o Unda22-VU-assembly.pdf Unda22-VU.kicad_pcb
kicad-cli pcb export pos --side front --units mm --format csv --smd-only --exclude-dnp -o SMT.csv Unda22-VU.kicad_pcb
"$raster" -singlefile -scale-to 2350 -png - < Unda22-VU-schematic.pdf > checks/schematic.png
"$raster" -singlefile -r 380 -W 1380 -H 1485 -png - < Unda22-VU-assembly.pdf > checks/assembly.png
python3 source/envelope.py >/dev/null
python3 source/model.py
python3 source/checks.py
python3 ../check_handoff.py --write
