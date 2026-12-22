# Unda22 · Windows player and hardware preview

From a source checkout run `python deploy/website/packages.py` and `python tools/build_downloads.py` at the repository root first. In the prepared website folder open [index.html](index.html) in a modern browser. The website, audio, fonts, drawings and desk planner work locally. No server or installation is required. [Windows downloads](download.html) are served directly from the site. The [release](https://git.kof22.com/KofTwentyTwo/Unda22/releases/tag/v1.1.0) is the upstream source.

See [site deployment](../deploy/website/README.md) for the read-only image and verification steps.

## Listen

Play the 3:12 **Blue Hour** study, jump between listening notes and switch among the eclipse, spectrum and stereo VU displays. The web player plays a recording. The [open-source app](https://git.kof22.com/KofTwentyTwo/Unda22) composes locally. The [24-bit FLAC](downloads/blue-hour-24bit.flac) is included for listening away from the browser.

The [listening room](flow.html) pairs short passages with a rhythm diagram, envelope measurements and the sources behind the desktop studies. Serve it at /flow or open it locally.

## Try a layout

Open the [hardware engineering preview](hardware.html).

Select **Check alignment** below the cover drawing to see the shared bezel edges. In **Hardware**, open the [U-Case fit study](downloads/Unda22-stock-case.zip) for the current design and supplier notes. Open the [dock kit](downloads/Unda22-dock.zip) to see the back plates and row carriers. Use [these three samples](downloads/Unda22-print-samples.zip) for a PA12 quote. [Watch the two-minute system film](assets/hardware.mp4) to see how the pieces fit together.

Start with Core, add VU and compare desktop and rack arrangements. Each bay is 110 mm wide. Desk rows include 3.45 mm pads for a 47.65 mm pitch. The rack uses 44.45 mm rows. Monitor is a pair of passive speakers that sits outside the frame.

- [Earlier equipment manual](downloads/Unda22-manual.pdf)
- [Earlier 41 mm outlines](downloads/Unda22-fit-study.pdf) · Print at 100% and verify the reference scale.
- [Earlier panel blanks](downloads/Unda22-panels.zip) · OpenSCAD, STL, SVG and printing notes for fit checks
- [Brand guide](notes/brand.md) and [vector artwork](brand/)
- [Hardware design notes](notes/hardware.md) and [product copy](catalog.js)

## Design status

All eight hardware products are proposals. Core starts with USB playback and headphone listening. The standalone Player runs the engine locally with its own controls and audio output. Windows is the desktop app platform. The analog Core driver, VU and Power boards have initial KiCad layouts and simulation checks. The [printed fit kit](downloads/Unda22-stock-case.zip) includes editable dimensions, CAD sources and STL files. All are unbuilt. The [rear dock models](downloads/Unda22-dock.zip), cable clearance, heat and attachment details need physical samples. The printed outlines and panel blanks are for evaluating size and spacing only.

### Product pictures

Choose [Desk dock](index.html#rear-dock) or [Rack bridge](index.html#rack-bridge) to see the finished covers, the boards underneath and the fronts. Connections shows the bare plates and standalone adapter. [Fit covers](assets/rear-dock.mp4) plays a nine-second silent sequence from the film. The [PCB cover download](downloads/Unda22-bridge-covers.zip) includes separate artwork and the new rack cover shapes for unpowered checks. Open a view to inspect the full resolution. See [film credits](notes/film.md) for visual sources and the engineering scope.

## App references and credits

Based on KofTwentyTwo/Unda22 at revision `799eaa985a10ac1f59cbc4d308b9c302016c9e32`. The listening study comes from `docs/aphelion-blue-hour-prototype.mp3`. Cue timings follow `docs/Blue-Hour.md`. The web displays adapt `BlueHour.hlsl`, `SpectrumMeter.cs` and `StereoVu.cs`. The mark derives from the application's `app-icon.svg`.

See the [Unda22 software license](downloads/Unda22-LICENSE.txt) and the bundled font notices for [DM Sans](assets/dm-sans-LICENSE.txt) and [IBM Plex Mono](assets/ibm-plex-mono-LICENSE.txt).
