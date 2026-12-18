#!/usr/bin/env bash
# Use only in a disposable checkout with KiCad 9.0.8 and the standard libraries.
set -euo pipefail

cd "$(dirname "$0")/.."
python3 interconnect/generate.py
for board in RackBridge DockCoupon LevelCard
do
   (
      cd "$board"
      mkdir -p checks fabrication
      kicad-cli version > checks/version.txt
      kicad-cli sch erc --severity-all --exit-code-violations -o checks/ERC.txt "$board.kicad_sch"
      kicad-cli pcb drc --schematic-parity --severity-all --all-track-errors --exit-code-violations -o checks/DRC.txt "$board.kicad_pcb"
      kicad-cli sch export pdf -o checks/Schematic.pdf "$board.kicad_sch"
      kicad-cli sch export netlist --format kicadxml -o checks/connectivity.xml "$board.kicad_sch"
      sed -i -E 's#(<(source|uri)>)[^<]*/#\1#' checks/connectivity.xml
      kicad-cli pcb export svg --mode-single --page-size-mode 2 --black-and-white -l F.Silkscreen,Edge.Cuts,F.Mask,F.Fab -o checks/Assembly.svg "$board.kicad_pcb"
      sed -i 's/[[:space:]]*$//' checks/Assembly.svg
      layers=F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts
      if [[ "$board" != LevelCard ]]; then layers="$layers,F.Paste"; fi
      kicad-cli pcb export gerbers --subtract-soldermask -l "$layers" -o fabrication/ "$board.kicad_pcb"
      kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-report --report-path checks/drills.txt -o fabrication/ "$board.kicad_pcb"
   )
done
python3 -m interconnect.verify_cam --write
