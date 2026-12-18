#!/usr/bin/env bash
# Regenerate from a disposable checkout. KiCad CLI 9.0.8, pcbnew and Gerbonara 1.6.3.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/../../../hardware/boards${PYTHONPATH:+:$PYTHONPATH}"
test "$(kicad-cli version)" = '9.0.8'
python3 source/design.py
for name in AmpPort AmpRack AmpDesk; do
   (
      cd "$name"
      mkdir -p checks fabrication
      sch="$name.kicad_sch"
      pcb="$name.kicad_pcb"
      kicad-cli version >checks/version.txt
      kicad-cli sch erc --severity-all --exit-code-violations -o checks/ERC.txt "$sch"
      kicad-cli pcb drc --schematic-parity --severity-all --all-track-errors --exit-code-violations -o checks/DRC.txt "$pcb"
      kicad-cli sch export svg -o checks/ "$sch"
      kicad-cli sch export netlist --format kicadxml -o checks/connectivity.xml "$sch"
      sed -i -E 's#(<(source|uri)>)[^<]*/#\1#' checks/connectivity.xml
      kicad-cli pcb export ipcd356 -o "checks/$name.d356" "$pcb"
      kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet --black-and-white -l F.Silkscreen,Edge.Cuts,F.Mask -o checks/Front.svg "$pcb"
      kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet --black-and-white --mirror -l B.Silkscreen,Edge.Cuts,B.Mask -o checks/Back.svg "$pcb"
      # KiCad flips left to right. A further half-turn shows the installed bridge from the rear.
      if [[ "$name" != AmpPort ]]; then
         sed -i -E 's/(viewBox="0.0000 0.0000 ([.0-9]+) ([.0-9]+)">)/\1\n<g transform="translate(\2 \3) rotate(180)">/;s|</svg>|</g>\n</svg>|' checks/Back.svg
      fi
      kicad-cli pcb export step --no-components --include-tracks --include-pads --user-origin 0x0 --force -o "$name.step" "$pcb"
      kicad-cli pcb export gerbers --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts -o fabrication/ "$pcb"
      kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-report --report-path checks/drills.txt -o fabrication/ "$pcb"
      sed -i 's/[[:space:]]*$//' checks/*.svg checks/*.d356 "$name.step"
   )
done
python3 source/verify_cam.py --write
python3 source/cam_faults.py
