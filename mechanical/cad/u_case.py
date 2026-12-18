"""Lincoln Binns U-Case 1 fit parts. All printable exports are bed-down in mm."""
import csv
import json
import math
import re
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
dial = system["dial"]
meters = case["meters"]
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


def emit(folder, name, item, step_only=False):
    if len(item.solids().vals()) != 1 or not item.val().isValid():
        raise ValueError(name)
    src = CAD / folder
    dst = OUT / folder
    src.mkdir(exist_ok=True, parents=True)
    dst.mkdir(exist_ok=True, parents=True)
    step = src / (name + ".step")
    cq.exporters.export(item, str(step))
    body_text = "\n".join(s.rstrip() for s in step.read_text().splitlines())+"\n"
    step.write_text(re.sub(r"(?<=Model',')\d{4}-[\dT:-]+", "2026-12-17T00:00:00",
                           body_text), newline="\n")
    if step_only:
        return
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
            # Same visible rebate on all four faces. VU adds a rear shoulder
            # for the optical mask and the separately retained movement.
            if model=="VU":
                a=a.cut(rect(x,0,size,glass["height"],3,glass["radius"],thick-1.2))
                a=a.cut(rect(x,0,meters["width"]+1,meters["height"]+1,6,.8,-1))
            else:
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
            # M2 countersunk fasteners are fully hidden under the dial.
            for s in (-1,1):
                x0=xx+s*dial["screwOffset"]
                a=a.cut(pin(x0,0,2.3))
                a=a.cut(cq.Solid.makeCone(1.15,2.25,1.1,
                    cq.Vector(x0,0,thick-1.05),cq.Vector(0,0,1)))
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
    rear=tray["boardRearByModule"][model]
    front=rear-bd
    height=max(height,tray["componentHeightByModule"][model])
    if (front < 32 or w-5 < bw or boss+1.6+height > body["componentHeight"]
            or rear > d-10):
        raise ValueError(model+" exceeds nominal envelope")
    # Full-length outer runners and two end rails keep the tray captive between end plates.
    a = rect(0,d/2,w,d,t,1)
    for y, depth in [(front/2,front-13), (front+bd/2,bd-15),
                     ((d+rear)/2,d-rear-13)]:
        a = a.cut(rect(0,y,w-16,depth,5,min(3,depth/3),-1))
    # The PCB rests only on four bosses. No screw threads are assumed in the PCB.
    for x in (-bw/2+inset,bw/2-inset):
        for y in (front+inset,rear-inset):
            a = a.union(pin(x,y,tray["bossDiameter"],t-.15,boss+.15))
            a = a.cut(pin(x,y,tray["pilot"]))
    return a


def d_socket(diameter, flat, length):
    """Flat dimension is the offset from the center, positive toward the index."""
    return pin(0,0,diameter,-1,length+2).cut(rect(12,flat+3,12,6,length+4,base=-2))


def level_parts():
    # The printable grip takes a finish-bored metal insert. Give the grip a
    # small conical lead-in on both ends without changing its maximum diameter.
    k=dial
    length=k["depth"]-k["backClearance"]
    grip=cq.Workplane("XY")
    last=0
    for z,bevel in ((0,.32),(.32,0),(length-.32,0),(length,.32)):
        outline=[]
        for i in range(k["knurlCount"]):
            for fraction,cut in ((0,0),(.36,0),(.60,k["knurlDepth"]),(.76,k["knurlDepth"])):
                a=(i+fraction)*math.tau/k["knurlCount"]
                radius=k["gripDiameter"]/2-cut-bevel
                outline.append((radius*math.cos(a),radius*math.sin(a)))
        grip=grip.workplane(offset=z-last).polyline(outline).close()
        last=z
    grip=grip.loft(ruled=True)
    grip=grip.cut(pin(0,0,k["hubPocket"],-1,1+k["shaftDepth"]))
    grip=grip.cut(rect(0,(k["markFrom"]+k["markTo"])/2,k["indexWidth"],
                       k["markTo"]-k["markFrom"],1,base=length-.48))
    def radial(radius):
        return cq.Solid.makeCylinder(radius,15,cq.Vector(0,0,k["clampPosition"]),cq.Vector(0,1,0))
    emit("controls","K01",grip.cut(radial(1.25)))
    # Machine this separately in brass. Ø2.5 is the tap drill for the M3 set screw.
    hub=pin(0,0,k["hubDiameter"],0,k["hubLength"])
    hub=hub.cut(d_socket(k["shaftDiameter"],k["shaftFlat"],k["hubLength"]))
    emit("controls","K01-hub",hub.cut(radial(1.25)),step_only=True)
    # The pocket opens toward the panel. Install the potentiometer and nut
    # before fitting the spacer to the rear of the front plate.
    t=k["shoulderSetback"]-thick
    carrier=rect(0,0,24.4,17,t,2)
    carrier=carrier.cut(pin(0,0,7.3)).cut(pin(0,0,14.4,k["subpanel"],t))
    for sign in (-1,1):
        carrier=carrier.cut(pin(sign*k["screwOffset"],0,2.3))
    emit("controls","RV1-spacer",carrier)
    # A coupon for a finished shaft and cap. Check the actual machined hub
    # separately over its full engagement, after clocking and clamp-up.
    strip=rect(0,0,92,20,thick,2).cut(pin(-46,0,4))
    for i,extra in enumerate((-.2,0,.2)):
        strip=strip.cut(pin(-36+i*16,0,button["pocketDiameter"]+extra))
        bore=d_socket(6+i*.1,1.5+i*.05,thick)
        strip=strip.cut(bore.translate((11+i*13,0,0)))
    emit("controls","fit-strip",strip)
    # Finished artwork, separate from any panel profile. The axis is (0,0).
    ezdxf.options.write_fixed_meta_data_for_testing=True
    art=ezdxf.new("R2010",units=ezdxf.units.MM)
    art.layers.add("PROOF_ONLY")
    for i in range(k["marks"]):
        angle=math.radians(k["startDegrees"]+i*k["stepDegrees"])
        inner=13.8 if i%4==0 else 14.45
        ticks=[(math.sin(angle)*r,math.cos(angle)*r) for r in (inner,15.5)]
        art.modelspace().add_lwpolyline(ticks,dxfattribs={"const_width":.24,"layer":"PROOF_ONLY"})
    art.saveas(OUT/"controls"/"K01-scale-300.dxf")


def button_parts():
    f=button["flangeThickness"]
    cap=pin(0,0,button["diameter"],f-.1,thick+button["depth"]+.1)
    cap=cap.edges(">Z").fillet(button["faceInset"])
    cap=cap.union(pin(0,0,button["flangeDiameter"],0,f))
    # Clock a common glyph location and capture the flange at full stroke.
    for sign,width in ((1,2.4),(-1,1.2)):
        cap=cap.union(rect(0,sign*6.75,width,1.5,f,.25))
    emit("controls","B01",cap)
    guide=rect(0,0,16.8,19,button["guideDepth"]+1.5,1.2)
    guide=guide.cut(pin(0,0,7.0)).cut(pin(0,0,13.8,1.5,4))
    for sign,width in ((1,3),(-1,1.8)):
        guide=guide.cut(rect(0,sign*6.9,width,1.9,4,.4,1.5))
    mechanism=button["switch"]
    # Flat backing gauge is the board envelope only. No electrical footprint.
    fixture=rect(0,0,16.8,19,1.6,1.2)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=sx*mechanism["postX"],sy*mechanism["postY"]
            guide=guide.cut(pin(x,y,2.9,-1,4.3))
            fixture=fixture.cut(pin(x,y,2.4))
    emit("controls","B01-guide",guide)
    emit("controls","B01-backing-gauge",fixture,step_only=True)


def meter_parts():
    # Two sets per instrument. The rear retainer leaves the terminals clear.
    mask=rect(0,0,46.6,30.6,1.0,1.1)
    mask=mask.cut(rect(0,0,meters["maskWidth"],meters["maskHeight"],4,.75,-1))
    emit("1-bay","VU-mask",mask)
    guide=rect(0,0,44,27,meters["depth"],1.1)
    guide=guide.cut(rect(0,0,meters["width"]+.6,meters["height"]+.6,
                         meters["depth"]+2,.3,-1))
    back=rect(0,0,44,27,1.8,1.1)
    back=back.cut(rect(0,0,35,15.5,4,.8,-1))
    for s in (-1,1):
        for t in (-1,1):
            guide=guide.cut(pin(s*16,t*11.4,2.9,meters["depth"]-3.5,5))
            back=back.cut(pin(s*16,t*11.4,2.4))
    emit("1-bay","VU-guide",guide)
    emit("1-bay","VU-retainer",back)


def cover(w):
    # Plain rectangles. Confirm actual thickness, edge offsets and length on a kit first.
    width = w-body["coverReduction"]
    depth = case["depth"]
    ezdxf.options.write_fixed_meta_data_for_testing = True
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
    level_parts()
    button_parts()
    meter_parts()
    with (OUT/"dimensions.csv").open("w",newline="") as f:
        wr=csv.writer(f,lineterminator="\n")
        wr.writerow(["group","part","x_mm","y_mm","z_mm"])
        wr.writerows(rows)


if __name__ == "__main__":
    build()
