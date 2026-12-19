#!/usr/bin/env bash
# Run in a disposable checkout with KiCad CLI 9.0.8 and its pcbnew bindings.
# SPDX-License-Identifier: MIT
set -euo pipefail
cd "$(dirname "$0")/.."
test "$(kicad-cli version)" = "9.0.8"
python3 -B entry/build.py
for folder in entry/Entry48 bridge/{AmpInlet,SupplyPort,Desk48,Rack48}; do
   (
      cd "$folder"
      name=$(basename "$folder")
      mkdir -p checks fabrication
      kicad-cli sch erc --severity-all --exit-code-violations -o checks/ERC.txt "$name.kicad_sch"
      kicad-cli pcb drc --schematic-parity --all-track-errors --severity-all --exit-code-violations -o checks/DRC.txt "$name.kicad_pcb"
      kicad-cli sch export netlist --format kicadxml -o checks/net.xml "$name.kicad_sch"
      sed -i -E 's#(<(source|uri)>)[^<]*/#\1#' checks/net.xml
      kicad-cli pcb export ipcd356 -o "checks/$name.d356" "$name.kicad_pcb"
      sed -i -E 's/[[:space:]]+$//' "checks/$name.d356"
      kicad-cli pcb export gerbers --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts -o fabrication/ "$name.kicad_pcb"
      kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th -o fabrication/ "$name.kicad_pcb"
   )
done
PYTHONPATH="$PWD/../../hardware/boards:${PYTHONPATH:-}" python3 -B entry/audit.py
