# Unda22 • hardware film archive

The encoded film shows the original metal face study. Its source is preserved in commit `ad42850`. The experimental smooth-tube scenes here use the revised printed Series A parts. For current U-Case samples see [the manufacturing guide](../../manufacturing/u-case/README.md) and [CAD renderer](../../mechanical/cad/render_fit.py). The archive does not represent current manufacturing intent.

The finished two-minute [site film](../../website/assets/hardware.mp4) plays locally. Find its [copy, chapters and credits](../../website/notes/film.md), [poster](../../website/assets/hardware-poster.jpg) and [WebVTT](../../website/assets/hardware.en.vtt). The [first independent review](review/independent-review.md) records feedback on the superseded 64-second study. The commissioning brief then expanded to include manufacturing, open firmware and five listening settings.

## Re-edit the text

The separate edit ZIP contains the text-free 1080p30 Rec.709 picture and lossless stereo score in `clean.mkv`. Extract it alongside `cut.json`, `render.py` and `UndaType.cs`. On Windows with Segoe UI, Python 3.10+, .NET Framework, FFmpeg and FFprobe, run `python render.py cut.json new-cut`. Use a new directory. The output includes the MP4, PCM editing copy, SRT, WebVTT, contact sheet, poster and level report. The type and timing tools derive from the Unda22 video skill.

## Rebuild the pictures

Use a local work copy. Input source frame 720 is film time zero. A frame number in the range 720–4319 maps to Blue Hour sample (496 + frame / 30) × 96000. Keep the same performance, clock and 30 Hz cadence. The scope code reads actual stereo samples and the VU driver uses the native analyzer's movement values. The unpowered exploded study parks its needles.

1. The capture helper `Export.cs` requires the native Unda22 showcase engine, graphics assemblies and Direct3D runtime from the companion project. Compile as the showcase export executable against those assemblies and .NET 10. Run it with folder `long` and selector `"eclipse spectrum"`. Build again with W=1920, H=1080 and change the first pass name from eclipse to stage. Run that version with folder `long` and selector `stage`. Confirm the master PCM has not changed. Compile `Scope.cs` against System.Drawing and run it in the same folder to generate the scope pass.
2. With KiCad 9 Python, standard STEP libraries and kicad-cli, run `python boards.py ../../hardware/boards assets`. The GLBs are included for convenience. All boards use their KiCad copper and placement. The VU exporter adds package models to a disposable copy. Some passives use approximate bodies. The missing Nano2 fuse and JST VH bodies on Power are represented by simplified envelopes placed at their footprint centers. Refresh the VU placement CSV and mechanical models if geometry changes.
3. The scene script uses Python 3.13, bpy 5.2.6, NumPy, mapbox-earcut, Windows fonts and an NVIDIA OptiX device. Run `python studio.py --set front --frames 927 --width 3840 --samples 48 --quality OPENIMAGEDENOISE` for a reference still. `--save` also writes an editable Blender scene. Millimeters are converted to meters on creation. Geometry outside the mechanical fit models is industrial design intent. Front views show optional secondary machining, ventilation and control finishes. The assembly uses the unvented S100 sleeve and a trial rear layout.
4. Run `python sequence.py` for film shots, then `python conform.py` followed by the edit command. Use empty output folders for changed pictures. Rendering the full sequence takes substantial time and local storage. The source capture runtime, intermediate frames and masters stay outside the working tree.

## Release check

Review the assembled film with sound before publishing. The local review used sample frames, captions, the encoded stream, model and geometry checks, and loudness measurements. No physical listening test, Linux deployment or device qualification has taken place. The final export measured −14.9 LUFS integrated with a −4.1 dB true peak. The site uses a smaller 1080p encode with the same audio.
