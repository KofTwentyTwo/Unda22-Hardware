#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
dest=$(realpath -m -- "${1:?Supply an empty output folder}")
test "$(kicad-cli version)" = 9.0.8
if [ -e "$dest" ] && [ -n "$(ls -A -- "$dest")" ]; then
    echo "Choose an empty output directory." >&2
    exit 2
fi
for opt in 1 2; do
    (
        name="Face$opt"
        python3 -B "$here/panel.py" "$opt" "$dest/$name"
        cd "$dest/$name"
        mkdir -p checks fabrication
        kicad-cli sch erc --severity-all --exit-code-violations -o checks/ERC.txt "$name.kicad_sch"
        kicad-cli pcb drc --all-track-errors --schematic-parity --severity-all --exit-code-violations -o checks/DRC.txt "$name.kicad_pcb"
        kicad-cli sch export netlist --format kicadxml -o build/nets.xml "$name.kicad_sch"
        kicad-cli pcb export pos --format csv --units mm -o build/raw-positions.csv "$name.kicad_pcb"
        kicad-cli pcb export ipcd356 -o "checks/$name.d356" "$name.kicad_pcb"
        kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet -l F.Fab,Edge.Cuts -o checks/Assembly.svg "$name.kicad_pcb"
        kicad-cli pcb export gerbers --subtract-soldermask -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts,F.Paste -o fabrication/ "$name.kicad_pcb"
        kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-report --report-path checks/drills.txt -o fabrication/ "$name.kicad_pcb"
        sed -i 's/[[:space:]]*$//' checks/*.svg checks/*.d356
    )
done
