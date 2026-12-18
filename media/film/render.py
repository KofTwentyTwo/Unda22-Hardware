"""Render a timed Unda22 cut with Windows vector lettering and an uninterrupted stereo score."""
# Copyright (c) 2026 James Maes (KofTwentyTwo)
# SPDX-License-Identifier: MIT

import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
FF = ["ffmpeg", "-nostdin", "-loglevel", "error", "-xerror", "-n"]
RATE = 30


def run(*args):
    subprocess.run(args, check=True)


def inspect(path):
    data = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    meta = json.loads(data)
    video = next((s for s in meta["streams"] if s["codec_type"] == "video"), None)
    audio = next((s for s in meta["streams"] if s["codec_type"] == "audio"), None)
    if video is None or audio is None:
        raise ValueError(f"Missing picture or sound in {path}")
    if (video["width"], video["height"], video["avg_frame_rate"]) != (1920, 1080, "30/1"):
        raise ValueError("Prepare 1920 × 1080 footage at a constant 30 fps.")
    if audio["channels"] != 2:
        raise ValueError("Supply the matching stereo score as the first audio stream.")
    return float(meta["format"]["duration"]), video, audio


def stamp(seconds, separator):
    mins, part = divmod(round(seconds * 1000), 60_000)
    hours, mins = divmod(mins, 60)
    return f"{hours:02}:{mins:02}:{part//1000:02}{separator}{part%1000:03}"


def schedule(spec, duration):
    rows, captions = [], []
    last = 0
    for i, cue in enumerate(spec["cues"]):
        start, end, kind = float(cue["start"]), float(cue["end"]), cue["style"]
        if not last <= start < end <= duration + .0001 or end - start < 2:
            raise ValueError(f"Cue {i+1} overlaps, exceeds picture or is too short.")
        if kind not in ("open", "focus", "line", "pair", "end","detail","routing"):
            raise ValueError(f"Unknown style {kind}")
        if (kind == "end" and abs(end-duration) > .01):
            raise ValueError("Finish end on the final frame.")
        text, detail = cue["text"].strip(), cue.get("detail", "").strip()
        if not text or bool(detail) != (kind in {"focus", "pair", "end", "routing"}):
            raise ValueError(f"Check text and detail for cue {i+1}")
        lines = [text] + ([detail] if detail else [])
        if any(any(ord(c) < 32 for c in line) or "-->" in line or "<" in line for line in lines):
            raise ValueError("Use plain text on one line per field.")
        rows.append(f"{start}\t{end}\t{kind}\t{text}\t{detail}")
        if kind == "open":
            lines[0] = "Unda22 · " + text
        if kind == "end":
            lines[0] = "Unda22 · " + lines[0]
        description = cue.get("caption", "\n".join(lines))
        if i == 0 and spec.get("music"):
            description = "[" + spec["music"] + "]\n" + description
        if not description.strip() or len(description.splitlines()) > 2 or len(description) > (end-start)*20:
            raise ValueError(f"Shorten cue {i+1} or use a longer interval.")
        captions.append((start, end, description, "10%" if kind in ("pair","line","detail","routing") else "77%"))
        last = end
    if not rows:
        raise ValueError("No cues in this edit.")
    return rows, captions


def sidecars(base, cues):
    for ext, separator in [("srt", ","), ("vtt", ".")]:
        blocks = [] if ext == "srt" else ["WEBVTT"]
        for index, (start, end, text, pos) in enumerate(cues, 1):
            number = f"{index}\n" if ext == "srt" else ""
            position = f" line:{pos}" if ext == "vtt" else ""
            blocks.append(f"{number}{stamp(start, separator)} --> {stamp(end, separator)}{position}\n{text}")
        (base.parent / (base.name + ".en." + ext)).write_text("\n\n".join(blocks)+"\n", encoding="utf-8", newline="\n")


def compose(spec, source, folder, rows, length, frames):
    with tempfile.TemporaryDirectory(prefix="unda-type-") as tmp:
        work = Path(tmp)
        exe, schedule_path = work / "Type.exe", work / "edit.tsv"
        schedule_path.write_text("\n".join(rows)+"\n", encoding="utf-8")
        compiler = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        run(compiler, "/nologo", "/platform:x64", "/codepage:65001", "/o+", "/r:System.Drawing.dll",
            "/out:"+str(exe), HERE / "UndaType.cs")
        decode = FF + ["-i", source, "-map", "0:v:0", "-an", "-frames:v", str(frames),
                       "-pix_fmt", "bgra", "-f", "rawvideo", "pipe:1"]
        fade = min(4, length / 6)
        audio = f"afade=t=in:d=0.6:curve=qsin,afade=t=out:st={length-fade-.12:.4f}:d={fade}:curve=hsin"
        encode = FF + ["-f", "rawvideo", "-s:v", "1920x1080", "-pix_fmt", "bgra", "-r", "30",
                       "-i", "pipe:0", "-i", source, "-t", str(length), "-map", "0:v:0", "-map", "1:a:0",
                       "-map_metadata", "-1", "-map_chapters", "-1", "-metadata", "title="+spec["title"],
                       "-metadata", "artist=James Maes · KofTwentyTwo", "-vf",
                       "scale=out_color_matrix=bt709:out_range=limited,format=yuv420p,setsar=1",
                       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                       "-c:v", "libx264", "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
                       "-threads", "12", "-preset", "fast", "-crf", "14", "-g", "60",
                       "-af", audio, "-ar", "48000", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart",
                       folder / "film.mp4"]
        with subprocess.Popen(decode, stdout=subprocess.PIPE) as picture:
            with subprocess.Popen([exe, schedule_path, str(frames)], stdin=picture.stdout, stdout=subprocess.PIPE) as title:
                picture.stdout.close()
                try:
                    subprocess.run(encode, stdin=title.stdout, check=True)
                finally:
                    title.stdout.close()
                if title.wait() or picture.wait():
                    raise RuntimeError("Picture decode or vector lettering failed.")
        if spec.get("master"):
            run(*FF, "-i", folder/"film.mp4", "-i", source, "-map", "0:v:0", "-map", "1:a:0",
                "-map_chapters", "-1", "-t", str(length), "-c:v", "copy", "-af", audio,
                "-c:a", "pcm_s24le", "-movflags", "+faststart", folder/"master.mov")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edit", type=Path, help="JSON cue sheet")
    parser.add_argument("output", type=Path, help="New folder for this render")
    args = parser.parse_args()
    spec = json.loads(args.edit.read_text(encoding="utf-8-sig"))
    source = (args.edit.resolve().parent / spec["source"]).resolve(strict=True)
    duration, _, _ = inspect(source)
    frames = round(duration * RATE)
    length = frames / RATE
    poster = float(spec["poster"])
    if not 0 <= poster < length or not math.isfinite(length):
        raise ValueError("Select a poster time inside the picture.")
    rows, cues = schedule(spec, length)
    folder = args.output.resolve()
    folder.mkdir(parents=True, exist_ok=False)
    compose(spec, source, folder, rows, length, frames)
    movie = folder / "film.mp4"
    _, video, audio = inspect(movie)
    if any(video.get(prop) != "bt709" for prop in ("color_primaries", "color_transfer", "color_space")):
        raise RuntimeError("Incomplete Rec.709 metadata in export.")
    if int(video["nb_frames"]) != frames or abs(float(audio["duration"]) - length) > .025:
        raise RuntimeError("The soundtrack or picture ended early.")
    sidecars(folder / "film", cues)
    run(*FF, "-ss", str(poster), "-i", movie, "-frames:v", "1", "-q:v", "1", "-update", "1", folder/"poster.jpg")
    times = "+".join(f"eq(n,{int((a+b)*RATE/2)})" for a,b,_,_ in cues)
    run(*FF, "-i", movie, "-vf", f"select='{times}',scale=432:244,tile=3x{(len(cues)+2)//3}",
        "-frames:v", "1", "-update", "1", folder/"review.png")
    with (folder / "levels.txt").open("w", encoding="utf-8") as report:
        subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-xerror", "-i", movie, "-af",
                        "ebur128=peak=true:framelog=verbose", "-f", "null", "-"], check=True, stderr=report)
    print(f"{movie} | {frames} frames, {len(cues)} cues. Check review.png and levels.txt before delivery.")


if __name__ == "__main__":
    main()
