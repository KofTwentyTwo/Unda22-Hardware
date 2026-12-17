# Unda22 · First review

Extract the folder and open [index.html](index.html) in a modern browser. The website, audio, fonts, drawings and desk planner work locally. No server or installation is required. Follow the source links online to see the app repository.

## Listen

Play the 3:12 **Blue Hour** study, jump between listening notes and switch among the eclipse, spectrum and stereo VU displays. The web player plays a recording. The [open-source app](https://git.kof22.com/KofTwentyTwo/Unda22) composes locally. The [24-bit FLAC](downloads/blue-hour-24bit.flac) is included for listening away from the browser.

## Try a layout

Select **Check alignment** below the cover drawing to see the shared bezel edges. In **Hardware**, open the [U-Case fit study](downloads/Unda22-stock-case.zip) for the current design and supplier notes. Use [these three samples](downloads/Unda22-print-samples.zip) for a PA12 quote. The [original film](assets/hardware.mp4) shows a superseded metal-front design.

Start with Core, add VU and compare desktop and rack arrangements. The grid uses a proposed 110 mm horizontal pitch and 44.45 mm vertical pitch. Module cases are slightly smaller to leave clearance. Monitor is a pair of passive speakers that sits outside the frame.

- [Earlier equipment manual](downloads/Unda22-manual.pdf)
- [Earlier 41 mm outlines](downloads/Unda22-fit-study.pdf) · Print at 100% and verify the reference scale.
- [Earlier panel blanks](downloads/Unda22-panels.zip) · OpenSCAD, STL, SVG and printing notes for fit checks
- [Brand guide](notes/brand.md) and [vector artwork](brand/)
- [Hardware design notes](notes/hardware.md) and [product copy](catalog.js)

## Design status

All eight hardware products are proposals. Core starts with USB playback and headphone listening. The standalone Player would run the engine on a Linux single-board computer with its own controls and audio output. Windows is the desktop app platform. The analog Core driver, VU and Power boards have initial KiCad layouts and simulation checks. The [printed fit kit](downloads/Unda22-stock-case.zip) includes editable dimensions, CAD sources and STL files. All are unbuilt. The rear panel blanks, cable clearance, heat and attachment details need physical samples. The printed outlines and panel blanks are for evaluating size and spacing only.

### Product pictures

The five current views are renders of the printable STL parts. Open a view to see the full resolution. [Film credits](notes/film.md) refer to earlier concept imagery.

## App references and credits

Based on KofTwentyTwo/Unda22 at revision `799eaa985a10ac1f59cbc4d308b9c302016c9e32`. The listening study comes from `docs/aphelion-blue-hour-prototype.mp3`. Cue timings follow `docs/Blue-Hour.md`. The web displays adapt `BlueHour.hlsl`, `SpectrumMeter.cs` and `StereoVu.cs`. The mark derives from the application's `app-icon.svg`.

See the [Unda22 software license](downloads/Unda22-LICENSE.txt) and the bundled font notices for [DM Sans](assets/dm-sans-LICENSE.txt) and [IBM Plex Mono](assets/ibm-plex-mono-LICENSE.txt).
