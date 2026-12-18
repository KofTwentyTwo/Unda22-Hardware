"""Refresh the scene's sleeve meshes and printed fit parts from the CAD study."""
from pathlib import Path
import shutil
import cadquery as cq

root = Path(__file__).resolve().parent
source = root.parents[1] / "mechanical/fit-study"
for code in ["S100", "D200"]:
    folder = source / code
    prefix = "" if code == "S100" else "D200-"
    body = cq.importers.importStep(str(folder / "sleeve.step"))
    cq.exporters.export(body, str(root / "assets" / (prefix + "sleeve.stl")),
                        tolerance=.025, angularTolerance=.08)
    for name in ["front-carrier.stl", "rear-blank.stl"]:
        shutil.copyfile(folder / name, root / "assets" / (prefix + name))
    for front in folder.glob("*-front.stl"):
        shutil.copyfile(front, root / "assets" / front.name)
for name in ["B01.stl", "K01.stl"]:
    shutil.copyfile(source / "controls" / name, root / "assets" / name)
for name in ["VU-sled.stl", "Core-sled.stl", "gauge-12mm.stl"]:
    shutil.copyfile(source / "S100" / name, root / "assets" / name)
