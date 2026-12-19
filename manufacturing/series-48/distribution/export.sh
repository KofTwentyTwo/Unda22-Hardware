#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Run in a disposable local directory. No ordering or commissioning.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
dest=$(realpath -m -- "${1:?Supply an empty output folder}")
if [ -e "$dest" ] && [ -n "$(ls -A -- "$dest")" ]; then
    echo "Choose an empty output directory." >&2
    exit 2
fi
test "$(kicad-cli version)" = 9.0.8
python3 -B "$here/design.py" "$dest"
cd "$dest"
mkdir -p checks fabrication
schematic=Distribution.kicad_sch
board=Distribution.kicad_pcb
kicad-cli version > checks/version.txt
kicad-cli sch erc --severity-all --exit-code-violations -o checks/ERC.txt "$schematic"
kicad-cli pcb drc --all-track-errors --schematic-parity --severity-all --exit-code-violations -o checks/DRC.txt "$board"
kicad-cli sch export netlist --format kicadxml -o build/nets.xml "$schematic"
kicad-cli sch export pdf -o build/Distribution.pdf "$schematic"
kicad-cli pcb export ipcd356 -o checks/Distribution.d356 "$board"
kicad-cli pcb export pos --format csv --units mm -o build/raw-positions.csv "$board"
kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet -l F.Fab,Edge.Cuts -o checks/Assembly.svg "$board"
kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet -l F.Silkscreen,Edge.Cuts,F.Mask -o checks/Legend.svg "$board"
kicad-cli pcb export gerbers --subtract-soldermask -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts -o fabrication/ "$board"
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-report --report-path checks/drills.txt -o fabrication/ "$board"
for option in Power1 Power2; do
    kicad-cli pcb export gerbers -l F.Paste -o "assembly/$option/" "build/$option.kicad_pcb"
    kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet -l F.Fab,Edge.Cuts -o "assembly/$option/Assembly.svg" "build/$option.kicad_pcb"
done
sed -i 's/[[:space:]]*$//' checks/*.svg checks/*.d356 assembly/*/*.svg
