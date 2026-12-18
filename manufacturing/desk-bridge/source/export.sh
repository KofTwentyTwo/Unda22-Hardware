#!/usr/bin/env bash
# Build in a disposable copy of the repository with KiCad 9.0.8, pcbnew and Gerbonara 1.6.3.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/../../hardware/boards${PYTHONPATH:+:$PYTHONPATH}"
python3 source/design.py
(
   cd DeskBridge
   mkdir -p checks fabrication
   kicad-cli version > checks/version.txt
   kicad-cli sch erc --severity-all --exit-code-violations -o checks/ERC.txt DeskBridge.kicad_sch
   kicad-cli pcb drc --schematic-parity --severity-all --all-track-errors --exit-code-violations -o checks/DRC.txt DeskBridge.kicad_pcb
   kicad-cli sch export pdf -o checks/Schematic.pdf DeskBridge.kicad_sch
   kicad-cli sch export netlist --format kicadxml -o checks/connectivity.xml DeskBridge.kicad_sch
   sed -i -E 's#(<(source|uri)>)[^<]*/#\1#' checks/connectivity.xml
   kicad-cli pcb export ipcd356 -o checks/DeskBridge.d356 DeskBridge.kicad_pcb
   kicad-cli pcb export svg --mode-single --page-size-mode 2 --black-and-white -l F.Silkscreen,Edge.Cuts,F.Mask,F.Fab -o checks/Assembly.svg DeskBridge.kicad_pcb
   sed -i 's/[[:space:]]*$//' checks/Assembly.svg checks/DeskBridge.d356
   kicad-cli pcb export gerbers --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,F.Paste -o fabrication/ DeskBridge.kicad_pcb
   kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-report --report-path checks/drills.txt -o fabrication/ DeskBridge.kicad_pcb
)
python3 source/verify_cam.py --write
python3 source/cam_faults.py
