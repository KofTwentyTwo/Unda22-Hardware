# Unda22 Series 48 · revision 02

**Hold procurement, fabrication, first power and release.** This is the integration
review for [issue 4](https://git.kof22.com/KofTwentyTwo/Unda22-Hardware/issues/4).
The files describe proposed electronics and fit parts. There are no qualified
assemblies, safe power procedures, measured audio ratings or approved vendors.

Start with the [amp and power study](supply.md), [assembly interfaces](interfaces.md),
[review and failure record](review.md)
and [off-board parts](external.csv). The archived 12 V Amp path and its J7 bridge
have different voltages, ratings and geometry. They are incompatible with this series.

## Choose one configuration

| Assembly | Equipment | Energy source | Fitted board items |
| --- | --- | --- | ---: |
| Power1 | One 108 mm unit for Core, VU and one meter | Isolated regulated 12 V, 2 A shutdown | 98 |
| Standalone-A4, A4L or A8 | 218 mm stereo Amp with LEVEL and MUTE | External isolated 48 V through its own Entry48 | 278 |
| Power2 | One 218 mm unit for five small outputs plus one reserved Amp feed | External isolated 48 V through Entry48 | 199 |
| Desk48-A4, A4L or A8 | Power 2 below Amp on 47.65 mm pitch | Single 48 V input to Power 2 | 444 |
| Rack48-A4, A4L or A8 | Power 2 on rear left and Amp on rear right in a 4-bay row | Same input with the rack outlet position | 444 |

Counts include directly fitted wire sets and exclude loose hardware. The two complete
configurations already include both units. Do not add the standalone or Power2
quantities to them. In `quantities-HOLD.csv` read **one column** for the desired
configuration. The per-reference index identifies every omission. Consult
`external.csv` separately for housings, harnesses and open purchasing items.
Choose **both** gain resistors together. A8 is the 8 Ω test option and
A4L reduces drive for the 4 Ω test. A4 is the higher-gain research option.
None can detect load impedance or limit speaker power. Power 1 can accompany a separately powered Amp. It has
no Amp outlet. Each control remains local, including analogue volume on Amp.
Power 2 can run alone only with a secured insulating blank over its output.

## Source index

| Directory | Design | Primary evidence |
| --- | --- | --- |
| [Amp](amp/README.md) | A48 four-layer TI TPA3255 stereo output stage, local 12 V, DC windows and RUN interlock | [Parts](amp/A48/BOM.csv) · [analysis](amp/checks/analysis.txt) |
| [Input](input/README.md) | AmpInput differential driver, AmpPanel mute and indication, existing dual-gang [LevelCard](../../hardware/boards/LevelCard/README.md) | [Gain options](input/assembly-variants.csv) · [inspection](input/checks/inspection.txt) |
| [Distribution](distribution/README.md) | SD2 common distributor with Power1 or Power2 population, Face1 or Face2 control board | [Variant BOM](distribution/cad/BOM.csv) · [load cases](distribution/simulation.txt) |
| [Entry](entry/README.md) | Shared high-current input with sustained overload latch and optional auxiliary tap | [Parts](entry/Entry48/BOM.csv) · [pin locations](entry/Entry48/contacts.csv) · [artwork](entry/Entry48/checks/CAM.txt) |
| [SupplyPort](bridge/SupplyPort/SupplyPort.kicad_pro) · [AmpInlet](bridge/AmpInlet/AmpInlet.kicad_pro) | Opposed rear terminal boards | [Desk48](bridge/Desk48/Desk48.kicad_pro) · [Rack48](bridge/Rack48/Rack48.kicad_pro) |
| [Simulation](simulation/) | Power, current, discharge, rail and copper estimates | [Bass](simulation/bass.csv) · [rail sweep](simulation/envelope.csv) · [protection limits](simulation/protection.csv) · [damping alternatives](damping/README.md) |
| [Mechanical](mechanical/fit.py) | Printed ends and carriers, spacer, optical baffle, bridge covers, aluminum spreader alternatives | [Board register](mechanical/register.json) · [extrusion constraints](../u-case/README.md) |

## Reproduce the review

Use a disposable checkout, Python 3.13 or newer, KiCad 9.0.8 with matching 3D
libraries and pcbnew bindings, ngspice 45.2, Gerbonara 1.6.3 and Shapely 2.2.0.
The standard-library checks and source archive run without CAD installations.
From this directory run the following commands.

```sh
for part in input amp distribution damping entry checks; do
   python3 -B -m unittest discover -s "$part" || exit 1
done
python3 -B checks/kit.py
```

For inspection exports run the following with the CAD environment active.
Use the [pinned mechanical environment](../../mechanical/cad/requirements.txt)
for the fit script. Verify the source seal before generating outputs.

```sh
python3 -B amp/verify.py
python3 -B input/verify.py
python3 -B checks/export.py
python3 -B mechanical/fit.py
python3 -B checks/kit.py --engineering
```

Outputs go under `out/SERIES-48` in the repository root. The source and extended
archives include a per-reference assembly index with FIT and DNP entries, source
hashes, reports and a separate hash inventory for the exact package. The extended
archive adds the three Amp CAM sets and STEP and STL fit exports. Repeated packaging
of identical inputs must match. KiCad regeneration can change metadata timestamps.
No supplier-ready combined stencil, panel or automatic machine rotations are implied.

For a new revision regenerate Entry and bridge artwork with `bash entry/export.sh`.
Recreate simulation tables with `python3 -B simulation/link.py`,
`python3 -B simulation/run.py` and `python3 -B simulation/storage.py`.
Regenerate [overload and failed-start studies](entry/README.md) separately.
The export includes an [independent board and IPC readback](checks/netread.py).
Follow the individual board guides for SD2
and the two Amp verifiers. Inspect actual changes, retain adverse cases and
compare generated geometry in a second checkout. Only then refresh
`python3 -B checks/kit.py --seal`. The source seal covers the shared register,
legacy control, board inputs, reports and scripts. It confers no approval.

Prepared for James Maes, Unda22 Hardware, 2026-12-19. Original designs and
fabrication data use CERN-OHL-P-2.0, code uses MIT and documentation uses
CC BY 4.0. See [license scope](../../LICENSING.md).
