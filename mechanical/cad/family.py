"""Generate the full-scale family drawing from the same registers as the solids."""
from pathlib import Path
import json
from math import sin, cos, radians

design = Path(__file__).resolve().parents[2] / "design/industrial"


def data(name):
    return json.loads((design / (name+".json")).read_text(encoding="utf8"))


face = data("series-a")
case = data("u-case-1")
dock = data("dock")
k = face["dial"]
b = face["button"]
g = face["glass"]
h = case["height"]
p = case["pitch"]
rack = dock["rack"]
bridge = dock["bridge"]
graphite = "#253235"
ink = "#213333"
paper = "#fffdf6"
metal = "#e4e6de"
teal = "#0a615c"
art = ['<svg xmlns="http://www.w3.org/2000/svg" width="594mm" height="420mm" viewBox="0 0 594 420">',
       '<title>Unda22 mechanical B · front, rear and longitudinal section · all dimensions in mm</title>',
       '<g stroke="#253235" fill="none" stroke-width=".26" stroke-linecap="round">']


def box(x,y,w,h,fill=paper,r=0):
    art.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{r}"/>')


def line(x,y,u,v,color=ink,width=.24):
    art.append(f'<path d="M{x},{y}L{u},{v}" stroke="{color}" stroke-width="{width}"/>')


def ring(x,y,r,fill=graphite):
    art.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')


def text(x,y,value,size=3.4,bold=500,color=ink,anchor="start"):
    art.append(f'<text x="{x}" y="{y}" fill="{color}" stroke="none" font-family="Arial,sans-serif" '
               f'font-size="{size}" font-weight="{bold}" text-anchor="{anchor}">{value}</text>')


def label(x,y,value,size=2.2):
    text(x,y,value,size,600,ink,"middle")


def dimension(x,u,y,value):
    for a in (x,u):
        line(a,y-1.5,a,y+1.5,teal)
    line(x,y,u,y,teal)
    text((x+u)/2,y-1.2,value,3.1,600,teal,"middle")


def front(name,left,y):
    width=case["width"]+(p if name in ("Player","Power","Amp") else 0)
    cy=y+h/2
    box(left,y,width,h,metal,2.4)
    box(left+.2,y+.3,width-.4,h-.6,paper,2.1)
    box(left+1.75,y+1.85,width-3.5,h-3.7,paper,1.1)
    for dx in [3.5,width-3.5]+([104.5,113.5] if name=="Player" else []):
        for z in (3.5,h-3.5):
            ring(left+dx,y+z,2.7)
    for dx in (19,width-19):
        box(left+dx-7.6,y+h,15.2,dock["pad"],graphite,1)
    if name in ("VU","Scope","Spectrum","Player"):
        n=2 if name=="VU" else 1
        w=(g["width"]-(n-1)*g["bridge"])/n
        for j in range(n):
            x=left+g["reveal"]+j*(w+g["bridge"])
            box(x,cy-g["height"]/2,w,g["height"],graphite,g["radius"])
            if name=="VU":
                box(x+4.5,cy-8.5,38,17,paper,.75)
                label(x+w/2,cy+1,"VU",3.5)
            else:
                text(x+w/2,cy+1,name.upper(),3.8,600,paper,"middle")
    for x,item in zip(face["panel"]["controlX"],face["controls"].get(name.lower(),[])):
        x+=left+(p if name=="Player" else 0)
        if item=="J01":
            ring(x,cy,7.75,metal)
            ring(x,cy,4.76,paper)
            ring(x,cy,3.2)
            label(x,y+h-11,"PHONES")
        if item=="readout":
            box(x-12.5,cy-6.5,25,13,graphite,1)
        if item and item.startswith("B01"):
            ring(x,cy,b["pocketDiameter"]/2,metal)
            ring(x,cy,b["diameter"]/2)
            label(x,y+h-11,item.split()[1])
        if item=="K01":
            ring(x,cy,k["gripDiameter"]/2)
            line(x,cy-k["markFrom"],x,cy-k["markTo"],paper,k["indexWidth"])
            for i in range(k["marks"]):
                angle=radians(k["startDegrees"]+i*k["stepDegrees"])
                r=13.8 if i%4==0 else 14.45
                line(x+r*sin(angle),cy-r*cos(angle),x+15.5*sin(angle),cy-15.5*cos(angle))
            label(x,cy+17.85,"LEVEL",1.8)
    if name=="Power":
        for j in range(6):
            ring(left+84+j*10,cy,1.5)
        label(left+174,cy+1,"DC DISTRIBUTION",3)
    if name=="Amp":
        for j in range(2):
            ring(left+77+j*13,cy,1.5)
        for j in range(27):
            box(left+104.1+j*3.8,cy-9.5,1.8,19,graphite,.8)
        label(left+38,cy+1,"STEREO POWER AMPLIFIER",3)


box(0,0,594,420,"#ffffff")
text(16,12,"Unda22     /     Family dimensions",6.4,700)
text(575,12,"MECHANICAL B     ·     A2     ·     1:1 AT 100%     ·     mm     ·     UNPOWERED FIT",3.5,650,teal,"end")
line(16,17,578,17,teal,.5)
text(16,24,"01     FRONT     /     DESK",3.8,650,teal)
dimension(128,238,25,"110 pitch")
for name,x,row in dock["stack"]:
    # Register lists the rear arrangement. Mirror about the pair center.
    w=218 if name in ("Player","Amp","Power") else 108
    front(name,24+218-w-x,30+(4-row)*dock["deskStep"])
for i,name in enumerate(("A","B","C","D","E")):
    text(16,53+i*dock["deskStep"],name,3.5,700,teal)
text(286,24,"02     SECTION     /     CONTINUOUS BODY",3.8,650,teal)
x=335
z=67
depth=case["depth"]
box(x,z-h/2,depth,h,paper)
for y in (z-h/2,z+h/2-2):
    box(x,y,depth,2,metal)
for u in (x-4.8,x+depth):
    box(u,z-21.8,4.8,43.6,metal,.4)
box(x-3-k["depth"],z-12.31,12.4,24.62,graphite,.4)
box(x,z-8.5,7.2,17,metal)
box(x+7.2,z-4.85,9.55,11.35,graphite)
box(x+.5,z+13,159,1.6,teal)
box(x+66.5,z+7.4,70,1.6,teal)
box(x+depth+3+4.1,z-19.8,18,39.6,graphite,1)
box(x+depth+3+22.78,z-12.8,2.32,25.6,teal,.25)
dimension(x,x+depth,38,"160 rail cut")
dimension(x-4.8,x+depth+4.8,96,"169.6 over lips on desk")
text(285,65,"LEVEL",3.2,650)
text(285,71,"13.02 from web")
text(529,65,"CAP",3.2,650)
text(529,71,"25.1 from web")
text(286,107,"Depth envelopes shown together for clearance. Allow additional space for plugs and cable bends.")
text(286,118,"03     FRONT DATUMS     /     X RIGHT FROM BODY LEFT, Z UP FROM BOTTOM",3.8,650,teal)
entries=[
    ("A","Player","Screen 54     ·     Transport 123, 142, 164.5     ·     Level 197"),
    ("B","VU and Scope","VU 28.5, 79.5     ·     Scope 164     ·     Same 5 mm side margins"),
    ("C","Spectrum and Core","Screen 54     ·     Phones 123     ·     Mute 142     ·     Level 197"),
    ("D","Amp","Status 77, 90     ·     Vent centers 105 through 203.8 at 3.8 pitch"),
    ("E","Power","Standby 13     ·     Six indicators 84 through 134 at 10 pitch"),
    ("","Control axis","Z 22.1     ·     31 high glazing     ·     6.6 to top and bottom"),
    ("","Desk pitch","47.65 per row including a 3.45 compressed pad     ·     Five rows 238.25"),
    ("","Rack pitch","44.45 per row     ·     Remove pads     ·     Separate 2 mm steel frames"),
    ("","Rack mounting","482.6 width     ·     Slot centers 465.1 apart, 15.875 above and below each row"),
    ("","Bridge","250 × 20 board     ·     220 connector centers     ·     272 × 25.6 cap"),
    ("","Service","Support modules first     ·     Remove cap, side shells, then the bridge straight back")]
for j,(a,b,c) in enumerate(entries):
    y=128+j*11.1
    line(286,y+4,578,y+4,"#beccc8")
    text(286,y,a,3.4,650,teal)
    text(298,y,b,3.65,650)
    text(368,y,c,3.6)
text(286,257,"Installation envelope only. Inspect the retained hardware and assembly notes before fitting.",3.4,500,teal)
text(16,274,"04     REAR     /     3U     ·     FOUR BAYS     ·     X RIGHT FROM FIELD LEFT",3.8,650,teal)
rx=77
ry=279
step=dock["rackStep"]
box(rx-21.3,ry+.4,482.6,3*step-.8,metal,1)
for i,modules in enumerate((("Scope","VU","Player"),("Core","Spectrum","Vent"),("Power","Amp"))):
    cy=ry+(i+.5)*step
    xx=rx
    for name in modules:
        w=218 if name in ("Player","Power","Amp","Vent") else 108
        box(xx+1,cy-h/2,w,h,paper,2.1)
        for delta in [4.5,w-2.5]+([105.5,114.5] if name=="Player" else []):
            for dz in (-18.6,18.6):
                ring(xx+delta,cy+dz,2.7)
        if name=="Vent":
            for j in range(-100,101,4):
                if abs(j)>31:
                    box(xx+109.1+j,cy-11,1.8,22,graphite,.8)
        for kind,offset,_ in dock["external"].get(name,[]):
            if kind=="usb":
                box(xx+1+offset-5.1,cy-2.3,10.2,4.6,graphite,1.9)
            elif kind=="supply":
                box(xx+1+offset-6.7,cy-6,13.4,12,graphite,.9)
            else:
                ring(xx+1+offset,cy,5.4)
        xx+=w+2
    for s in (-1,1):
        for j in (-1,1):
            box(rx+220+s*rack["railCenters"]/2-5.2,cy+j*rack["slotOffset"]-3.6,10.4,7.2,paper,3.5)
for cx in (rx+110,rx+330):
    box(cx-dock["span"]/2,ry+step/2-19.8,dock["span"],2*step+39.6,graphite,4)
    for s in (-1,1):
        ring(cx,ry+1.5*step+s*(step+dock["retainer"]["offset"]),1.9,metal)
box(rx+220-bridge["capWidth"]/2,ry+step/2-bridge["capHeight"]/2,bridge["capWidth"],bridge["capHeight"],graphite,2.2)
for s in (-1,1):
    ring(rx+220+s*(110+bridge["capFastener"]),ry+step/2,1.9,metal)
text(rx+220,ry+step/2+2,"Unda22",6,700,paper,"middle")
dimension(454,554,274,"100 scale check")
art.append("</g></svg>")
(design/"family.svg").write_text("\n".join(art)+"\n",encoding="utf8",newline="\n")
