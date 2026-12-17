"""Package the printable study and three separate quotation samples."""
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parents[1]
dest = root / "website/downloads"
gallery = root / "website/assets/gallery"
dest.mkdir(parents=True, exist_ok=True)
study = root / "manufacturing/u-case"
intro = """# Unda22 • Enclosure study

Open [the assembly notes](manufacturing/u-case/README.md) first.
See [sources and quote requests](manufacturing/u-case/sourcing.md) for the
stock rail kit, alternatives and PA12 sampling procedure.
The views show actual printable geometry rendered from STL.
This is an unpowered mechanical fit study. No parts have been physically qualified.
The single, paired and continuous wide configurations have different ends.
"""

def verify(path):
    with zipfile.ZipFile(path) as archive:
        error = archive.testzip()
        if error:
            raise ValueError(error)
        print(path.name, len(archive.namelist()), "files,", path.stat().st_size, "bytes")


samples = dest / "Unda22-print-samples.zip"
with zipfile.ZipFile(samples, "w", zipfile.ZIP_DEFLATED) as out:
    for rel in ("1-bay/rail-gauge-1.6.stl", "1-bay/rail-gauge-1.4.stl", "controls/fit-strip.stl"):
        out.write(study / rel, Path(rel).name)
verify(samples)

kit = dest / "Unda22-stock-case.zip"
with zipfile.ZipFile(kit, "w", zipfile.ZIP_DEFLATED) as out:
    out.writestr("README.md", intro)
    for folder in (study, root / "mechanical/u-case"):
        for p in sorted(folder.rglob("*")):
            if p.is_file() and p.suffix.lower() in {".csv", ".md", ".dxf", ".stl", ".step"}:
                out.write(p, p.relative_to(root))
    for rel in ("mechanical/cad/u_case.py", "mechanical/cad/render_fit.py",
                "mechanical/cad/requirements.txt", "design/industrial/series-a.json",
                "design/industrial/u-case-1.json", "tools/check_u_case.py",
                "mechanical/fit-study/controls/K01.step", "mechanical/fit-study/controls/fit-strip.step"):
        out.write(root / rel, rel)
    for name in ("core", "paired", "fronts", "power", "controls"):
        out.write(gallery / ("fit-" + name + ".jpg"), "views/" + name + ".jpg", zipfile.ZIP_STORED)
    out.write(samples, samples.name, zipfile.ZIP_STORED)
verify(kit)
