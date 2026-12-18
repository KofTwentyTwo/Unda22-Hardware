# Unda22 Hardware

A modular hi-fi system for headphones, stereo speakers and people who like to see the music move. The aim is to let a listener order one finished unit, build the next from the same design and keep using both as the system grows.

**Engineering preview.** The hardware is in design. No physical prototype, speaker load or electrical performance has been qualified. The [Unda22 Windows player and music engine](https://git.kof22.com/KofTwentyTwo/Unda22) live in the companion repository.

## First build

Start with one [U-Case 1 rail kit](manufacturing/u-case/README.md) and an unpowered Core. The [supplier comparison](manufacturing/u-case/sourcing.md) includes the exact order code, competing extrusions, sheet suppliers and sample quote requests for PCBWay and JLC3DP. Print the ends, tray, button and dial. Use the [three test pieces](website/downloads/Unda22-print-samples.zip) before committing to a full run.

- [Download the study](website/downloads/Unda22-stock-case.zip) or browse the [STEP models](mechanical/u-case/), [print files](manufacturing/u-case/) and [assembly notes](manufacturing/u-case/README.md).
- [Industrial design](design/industrial/README.md) defines shared controls and alignment. The [stock rail dimensions](design/industrial/u-case-1.json) take precedence over earlier tubing experiments in [mechanical](mechanical/README.md).
- [Hardware](hardware/README.md) includes the Core analog driver, VU and low-voltage Power layouts. [Firmware](firmware/README.md) and the [system planner](software/stack.py) track proposed interfaces.
- The [rear dock](manufacturing/dock/README.md) adds removable row carriers, a reversible meter panel and desk or rack covers. Try the [dock kit](website/downloads/Unda22-dock.zip) with the rail samples. Connector openings remain provisional.
- The [review site](website/index.html) includes the gallery, interactive layout planner and [two-minute film](media/film/README.md). The film shows the [desk dock](website/index.html#rear-dock) at 1:32 and the [rack bridge](website/index.html#rack-bridge) at 1:36.5. The [PCB covers](manufacturing/bridge-covers/README.md) have a separate unpowered fit kit.

Spectrum, Scope, Linux SBC Player, Amp and the passive Monitor pair remain concepts. The project aims to publish buildable open designs. Hardware licensing, physical qualification and release are pending.

## Verification

Run `python tools/check_design.py` and `python -m unittest discover -s software` from the repository root. For CAD, install [the pinned dependencies](mechanical/cad/requirements.txt) in a Python 3.12 virtual environment and run `python tools/check_u_case.py`. The [assembly notes](manufacturing/u-case/README.md) cover CAD regeneration. Refresh the views and slicer estimates after changing the parts, then run `python tools/package_u_case.py` to rebuild the downloads.

For a dock revision, run `python mechanical/cad/dock.py`, repeat the fit and slicing checks, and run `python tools/package_dock.py`. To exercise the planner, provide Node, playwright-core and a Chromium executable, then run `node tools/check_planner.cjs`. Run `node tools/check_gallery.cjs` in the same environment to test the rear animation, gallery, product sheets, audio handoff and film captions.
