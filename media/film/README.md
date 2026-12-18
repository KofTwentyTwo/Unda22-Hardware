# Unda22 · One piece at a time

The [two-minute film](../../website/assets/hardware.mp4) follows the [U-Case rail kit](../../manufacturing/u-case/README.md), printed controls, printed ends and [PCB dock and bridge](../../design/industrial/rack-bridge.md). At 1:32 one graphite cover conceals the five-row desk board. At 1:36.5 two upright shells close around the rack bridge and the marked cap seats over it. The 3U front at 1:46 uses the same frame and module order. The three leads shown at the end assume a local Player source, one external supply and passive speakers. A USB source has an additional connection.

See the [chapters and credits](../../website/notes/film.md), [poster](../../website/assets/hardware-poster.jpg), [WebVTT](../../website/assets/hardware.en.vtt) and [SRT](film.en.srt). The [independent review](review/independent-review.md) covers the earlier 64-second cut.

## Earlier mechanical studies

To recover the 18 original fit-study meshes, use the pinned
[CAD environment](../../mechanical/cad/requirements.txt) and run
`python media/film/sleeves.py` from the repository root. The two sleeve
meshes are exported from the original STEP models. The other files come
from the tracked fit study. Keep the generated film copies out of Git.
The U-Case and BENCH-01 drawings govern current mechanical review.

## Re-edit the text

The separate edit ZIP contains the text-free 1080p30 Rec.709 picture and lossless stereo score in `clean.mkv`. Extract it alongside `cut.json`, `render.py` and `UndaType.cs`. On Windows with Segoe UI, Python 3.10+, .NET Framework, FFmpeg and FFprobe, run `python render.py cut.json new-cut`. Use a new directory. The output includes the MP4, PCM editing copy, SRT, WebVTT, contact sheet, poster and level report. The type and timing tools derive from the Unda22 video skill.

## Rebuild the pictures

Use a local work copy. Input source frame 720 is film time zero. A frame number in the range 720–4319 maps to Blue Hour sample (496 + frame / 30) × 96000. Keep the same performance, clock and 30 Hz cadence. The scope code reads actual stereo samples and the VU driver uses the native analyzer's movement values. The unpowered exploded study parks its needles.

1. The capture helper `Export.cs` requires the native Unda22 showcase engine, graphics assemblies and Direct3D runtime from the companion project. Compile as the showcase export executable against those assemblies and .NET 10. Run it with folder `long` and selector `"eclipse spectrum"`. Build again with W=1920, H=1080 and change the first pass name from eclipse to stage. Run that version with folder `long` and selector `stage`. Confirm the master PCM has not changed. Compile `Scope.cs` against System.Drawing and run it in the same folder to generate the scope pass.
2. With KiCad 9 Python, standard STEP libraries and kicad-cli, run `python boards.py ../../hardware/boards assets`. The GLBs are included for convenience. These three modules use their KiCad copper and placement. The passive dock and bridge have illustrative copper and connector envelopes. The VU exporter adds package models to a disposable copy. Some passives use approximate bodies. The missing Nano2 fuse and JST VH bodies on Power are represented by simplified envelopes placed at their footprint centers. Refresh the VU placement CSV and mechanical models if geometry changes.
3. From this directory, set `UNDA_RENDER_WORK` to an absolute scratch directory containing the capture folder `long`. The scene script uses Python 3.13, bpy 5.2.6, NumPy, mapbox-earcut, Windows fonts and an NVIDIA OptiX device. In the [CAD environment](../../mechanical/cad/requirements.txt), run `python dock_parts.py` once to generate the two handed shells and the cap in `pcb-parts`. In the Blender environment try `python dock_study.py --set rack --shot closed --frames 3615:3750 --step 32 --folder proof --width 960 --samples 6` to check the cover motion. Use `--save` for an editable Blender scene. The models reference the repository's STL exports and design registers. Rail profiles, connector bodies, leads, fasteners and venting are simplified visual studies.
4. Run `python sequence.py` to render the shots, then `python conform.py --redo` to update the film in `pcb-edit` inside the scratch directory. Without `--redo`, existing sections of the right length are reused. Copy `render.py`, `UndaType.cs` and `cut.json` alongside `clean.mkv` there and follow the edit instructions above. Keep intermediate frames, masters and the capture runtime outside Git.

## Rear assembly detail

The gallery's [silent detail](../../website/assets/rear-dock.mp4) comes from the same native frames as the long film. Conform joins 135 desktop frames and 135 rack frames into `pcb-edit/rear-dock.mp4`. Copy it to the site assets. Update the website film, poster and captions, including the inline VTT in `index.html`, together. The player shows the clip only on request.

## Release check

Review the film with sound before publishing. Local checks cover sample frames, caption timing, the encoded streams, geometry and loudness. Physical listening and device qualification remain outstanding.
