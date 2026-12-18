# Unda22 Hardware

A modular hi-fi system for headphones, stereo speakers and people who like to see the music move. The aim is to let a listener order one finished unit, build the next from the same design and keep using both as the system grows.

**Public engineering preview.** The hardware is in design. No physical prototype, speaker load or electrical performance has been qualified. The [Unda22 Windows player and music engine](https://git.kof22.com/KofTwentyTwo/Unda22) live in the companion repository.

**Tier:** Internal. **Standards version:** KofTwentyTwo standards v1.2.1 is the
adoption baseline. The [hardware profiles](https://git.kof22.com/KofTwentyTwo/standards/pulls/68)
merged in standards commit `89affd2`. Conformance and build decisions are tracked in
[readiness](docs/readiness.md). See [security](SECURITY.md),
[contributions](CONTRIBUTING.md) and [license scope](LICENSING.md).

## How to use

Use the editable [circuit and board files](hardware/boards/) and [mechanical source](mechanical/)
for engineering review. Keep the assemblies unpowered. The
[manufacturing checks](docs/readiness.md) distinguish the individual test articles
from an integrated system.

## Installation

Use Python 3.13 for the host tooling and a C11 compiler for the panel tests.
Install the isolated CAD environment from [mechanical requirements](mechanical/cad/requirements.txt)
for detailed fit checks. Regeneration of electronic designs needs KiCad 9.0.8,
matching libraries and Python bindings, plus ngspice 45.2. Consult each board's
instructions before regeneration.

## Build from source

Run `python tools/build_downloads.py` to assemble the offline website downloads
from the tracked sources. ZIP archives are generated locally and excluded from
version control. Run the tests in [CONTRIBUTING.md](CONTRIBUTING.md).
Use a disposable work copy for CAD regeneration. No hardware programming or
manufacturing order is part of this build.

## BENCH-01 review kit

Use the [build register](docs/hardware-review.md) and [board list](docs/readiness.md).
Run `python tools/build_review.py` to package all six PCB designs, three BOM tables,
the reviewed mechanical files and the evidence record in `out/BENCH-01`.
Fabrication and first power remain on hold.

## DOCK-02 desktop fixture

The [two-row dock study](manufacturing/desk-bridge/README.md) adds a
47.65 mm bridge, two breakout boards, a printable alignment frame and an
unpowered inspection procedure. Run
`python manufacturing/desk-bridge/source/kit.py --build` for the separate
review archive. The [rail calculation](manufacturing/desk-bridge/budget.csv)
exceeds the Amp drop allocation in both layouts. The
[review](manufacturing/desk-bridge/review.md) keeps fabrication and power on hold.

## POWER-01 amplifier branch

The [amp supply study](manufacturing/power-path/README.md) separates the
amplifier current from the signal dock. It includes two layouts, three
routed boards, keyed seats, a [parts list](manufacturing/power-path/assembly.csv)
and a separate [protection schematic](manufacturing/power-path/protection/README.md).
Both spans meet the calculated DC allocation only with a revised interface
and unverified contacts. The protection design fails a short-circuit
simulation. [Fabrication and power remain on hold](manufacturing/power-path/review.md).

## POWER-02 interruption study

The [new schematic and analysis](manufacturing/power-02/README.md) test the
Amp branch under shorts and rapidly changing loads. The circuit fails
both. The [candidate BOM](manufacturing/power-02/circuit/BOM.csv) is for
review only. Keep fabrication and power [on hold](manufacturing/power-02/review.md).

## First build

Start with one [U-Case 1 rail kit](manufacturing/u-case/README.md) and an unpowered Core. The [supplier comparison](manufacturing/u-case/sourcing.md) includes the exact order code, competing extrusions, sheet suppliers and sample quote requests for PCBWay and JLC3DP. Print the ends, tray, button and dial. Use the [three test pieces](manufacturing/u-case/README.md) before committing to a full run.

- [Build the downloads](tools/build_downloads.py) or browse the [STEP models](mechanical/u-case/), [print files](manufacturing/u-case/) and [assembly notes](manufacturing/u-case/README.md).
- [Industrial design](design/industrial/README.md) defines shared controls and alignment. The [stock rail dimensions](design/industrial/u-case-1.json) take precedence over earlier tubing experiments in [mechanical](mechanical/README.md).
- [Hardware](hardware/README.md) includes the Core analog driver, VU and low-voltage Power layouts. [Firmware](firmware/README.md) and the [system planner](software/stack.py) track proposed interfaces.
- The [rear dock](manufacturing/dock/README.md) adds removable row carriers, a reversible meter panel and desk or rack covers. Try the [dock kit](manufacturing/dock/) with the rail samples. Connector openings remain provisional.
- The [review site](website/index.html) includes the gallery, interactive layout planner and [two-minute film](media/film/README.md). The film shows the [desk dock](website/index.html#rear-dock) at 1:32 and the [rack bridge](website/index.html#rack-bridge) at 1:36.5. The [PCB covers](manufacturing/bridge-covers/README.md) have a separate unpowered fit kit.

Spectrum, Scope, Linux SBC Player, Amp and the passive Monitor pair remain concepts. The project aims to publish buildable open designs. Original sources use the licenses listed in [LICENSING.md](LICENSING.md). Physical qualification and release are pending.

## Verification

Run `python tools/check_design.py` and `python -m unittest discover -s software` from the repository root. For CAD, install [the pinned dependencies](mechanical/cad/requirements.txt) in a Python 3.12 virtual environment and run `python tools/check_u_case.py`. The [assembly notes](manufacturing/u-case/README.md) cover CAD regeneration. Refresh the views and slicer estimates after changing the parts, then run `python tools/package_u_case.py` to rebuild the downloads.

For a dock revision, run `python mechanical/cad/dock.py`, repeat the fit and slicing checks, and run `python tools/package_dock.py`. To exercise the planner, provide Node, playwright-core and a Chromium executable, then run `node tools/check_planner.cjs`. Run `node tools/check_gallery.cjs` in the same environment to test the rear animation, gallery, product sheets, audio handoff and film captions.
