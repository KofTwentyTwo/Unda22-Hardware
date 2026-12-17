"""Lincoln Binns U-Case 1 fit parts. All printable exports are bed-down in mm."""
import csv
import json
from pathlib import Path

import cadquery as cq
import ezdxf
import trimesh

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "manufacturing/u-case"
CAD = ROOT / "mechanical/u-case"
DESIGN = ROOT / "design/industrial"
system = json.loads((DESIGN / "series-a.json").read_text())
case = json.loads((DESIGN / "u-case-1.json").read_text())
face, body, tray = [case[k] for k in ("ends", "body", "tray")]
button = system["button"]
glass = system["glass"]
axis = case["height"] / 2
thick = face["thickness"]
rise = face["recess"]
rows = []


def rect(x, y, w, d, h, r=0, base=0):
    a = cq.Workplane("XY", origin=(x, y, base)).rect(w, d).extrude(h)
    return a.edges("|Z").fillet(r) if r else a


def pin(x, y, diameter, base=-1, depth=10):
    return cq.Workplane("XY", origin=(x, y, base)).circle(diameter/2).extrude(depth)


def emit(folder, name, item):
    if len(item.solids().vals()) != 1 or not item.val().isValid():
        raise ValueError(name)
    src = CAD / folder
    dst = OUT / folder
    src.mkdir(exist_ok=True, parents=True)
    dst.mkdir(exist_ok=True, parents=True)
    step = src / (name + ".step")
    cq.exporters.export(item, str(step))
    step.write_text("\n".join(s.rstrip() for s in step.read_text().splitlines())+"\n")
    stl = dst / (name + ".stl")
    cq.exporters.export(item, str(stl), tolerance=.015, angularTolerance=.07)
    mesh = trimesh.load_mesh(stl)
    if not mesh.is_volume or len(mesh.split()) != 1 or not mesh.is_watertight:
        raise ValueError(stl)
    mesh.apply_translation(-mesh.bounds[0])
    mesh.export(stl)
    rows.append([folder, name, *mesh.extents.round(3)])
    print(*rows[-1], flush=True)


def ends(group, w, split=False):
    # Nominal stock corner centers sit 3.5 mm from each edge.
    dx, dy = w/2 - face["screwOffset"], axis - face["screwOffset"]
    pw, ph = w - 2*face["sideMargin"], 2*(axis-face["topMargin"])
    rim = face["rim"]
    plate = rect(0,0,pw,ph,thick+rise,face["corner"])
    pocket = rect(0,0,pw-2*rim,ph-2*rim,rise+1,1.1,thick)
    centers = [-dx,dx]
    if split:
        seam = (case["pitch"] - case["width"])/2 + face["screwOffset"]
        centers += [-seam,seam]
    for x in centers:
        for y in (-dy,dy):
            pocket = pocket.cut(pin(x,y,face["headKeepout"]))
    plate = plate.cut(pocket).faces(">Z").edges().fillet(.24)
    for x in centers:
        for y in (-dy,dy):
            plate = plate.cut(pin(x,y,face["screwThrough"]))
    blank = plate
    emit(group,"rear-blank",blank)
    return blank


def controls(blank, model, width):
    a = blank
    left = -width/2
    if model in ("VU","Scope","Spectrum","Player"):
        count = 2 if model == "VU" else 1
        size = (glass["width"]-(count-1)*glass["bridge"])/count
        for n in range(count):
            x = left+glass["reveal"]+size/2+n*(size+glass["bridge"])
            a = a.cut(rect(x,0,size,glass["height"],10,glass["radius"],-1))
    if model == "Player":
        left += case["pitch"]
    for x, item in zip(system["panel"]["controlX"],system["controls"].get(model.lower(),[])):
        xx = x+left
        if item == "J01":
            a = a.cut(pin(xx,0,system["phones"]["bore"]))
        elif item and item.startswith("B01"):
            a = a.cut(pin(xx,0,button["pocketDiameter"]))
        elif item == "readout":
            a = a.cut(rect(xx,0,25,13,10,1,-1))
        elif item == "K01":
            a = a.cut(pin(xx,0,8.2))
    if model == "Power":
        for j in range(6):
            a = a.cut(pin(left+84+j*10,0,3))
    if model == "Amp":
        for j in range(2):
            a = a.cut(pin(left+77+j*13,0,3))
        for j in range(27):
            a = a.cut(rect(left+105+j*3.8,0,1.8,19,10,.8,-1))
    return a


def board_carrier(w, model):
    bw, bd, inset, height = system["housing"]["boards"][model]
    t, d, boss = tray["railThickness"], tray["depth"], tray["bossHeight"]
    front = tray["boardRear"]-bd
    if (front < 32 or w-5 < bw or boss+1.6+height > body["componentHeight"]
            or tray["boardRear"] > d-10):
        raise ValueError(model+" exceeds nominal envelope")
    # Full-length outer runners and two end rails keep the tray captive between end plates.
    a = rect(0,d/2,w,d,t,1)
    for y, depth in [(front/2,front-13), (front+bd/2,bd-15),
                     ((d+tray["boardRear"])/2,d-tray["boardRear"]-13)]:
        a = a.cut(rect(0,y,w-16,depth,5,3,-1))
    # The PCB rests only on four bosses. No screw threads are assumed in the PCB.
    for x in (-bw/2+inset,bw/2-inset):
        for y in (front+inset,tray["boardRear"]-inset):
            a = a.union(pin(x,y,tray["bossDiameter"],t-.15,boss+.15))
            a = a.cut(pin(x,y,tray["pilot"]))
    return a


def cover(w):
    # Plain rectangles. Confirm actual thickness, edge offsets and length on a kit first.
    width = w-body["coverReduction"]
    depth = case["depth"]
    doc = ezdxf.new("R2010",units=ezdxf.units.MM)
    doc.modelspace().add_lwpolyline([(0,0),(width,0),(width,depth),(0,depth)],close=True)
    doc.saveas(OUT / f"quote-only-cover-{width}x{depth}-2mm.dxf")


def build():
    for size in case["sizes"]:
        bays = size["bays"]
        group = f"{bays}-bay"
        w = case["width"]+case["pitch"]*(bays-1)
        rail = w-body["carrierReduction"]-size["allowance"]
        blank = ends(group,w)
        for m in size["modules"]:
            emit(group,m+"-front",controls(blank,m,w))
        for t in (1.4,1.6):
            emit(group,f"rail-gauge-{t}",rect(0,0,rail,12,t,1))
        for name in size["trays"]:
            emit(group,name+"-tray",board_carrier(rail,name))
        if w != size["stockWidth"]:
            cover(w)
            paired = ends("paired",w,split=True)
            emit("paired","Player-front",controls(paired,"Player",w))
    # Grip and test strip are shared. B01 has a shorter stem to match the 3 mm web.
    for name in ("K01","fit-strip"):
        part=cq.importers.importStep(str(ROOT/"mechanical/fit-study/controls"/(name+".step")))
        emit("controls",name,part.rotate((0,0,0),(1,0,0),-90 if name=="K01" else 90))
    f=button["flangeThickness"]
    cap=pin(0,0,button["diameter"],f-.1,thick+button["depth"]+.1)
    cap=cap.edges(">Z").fillet(button["faceInset"])
    emit("controls","B01",cap.union(pin(0,0,button["flangeDiameter"],0,f)))
    with (OUT/"dimensions.csv").open("w",newline="") as f:
        wr=csv.writer(f,lineterminator="\n")
        wr.writerow(["group","part","x_mm","y_mm","z_mm"])
        wr.writerows(rows)


if __name__ == "__main__":
    build()
