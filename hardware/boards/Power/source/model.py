"""Power component clearance solids. The IRF4905PbF has a 4.5 mm nominal body lift."""
from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone

dest=Path(__file__).resolve().parents[1]/"models"
dest.mkdir(exist_ok=True)
model=STEPControl_Writer()
def box(x,y,z,width,depth,height):
    shape=BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),width,depth,height).Shape()
    assert model.Transfer(shape,STEPControl_AsIs)==IFSelect_RetDone

# A2 can be 2.03 to 2.92 mm while body depth A can reach 4.83 mm.
# This is a clearance solid spanning both extremes, including the live tab.
box(-2.795,-2.80,4.5,10.67,5.72,16.51)
for x in [0,2.54,5.08]:
    box(x-.505,-.305,-3.1,1.01,.61,3.54)
    box(x-.89,-.305,.44,1.78,.61,4.06)
assert model.Write(str(dest/"IRF4905.step"))==IFSelect_RetDone

model=STEPControl_Writer()
box(-.635,-1.27,1.52,3.81,2.54,3.14)
for x in [0,2.54]:
    box(x-.2,-.2,-3.1,.4,.4,4.62)
assert model.Write(str(dest/"C315.step"))==IFSelect_RetDone

# Littelfuse 453 maximum body from the manufacturer's page 4 drawing.
model=STEPControl_Writer()
box(-3.15,-1.47,0,6.30,2.94,2.94)
assert model.Write(str(dest/"453.step"))==IFSelect_RetDone

# Clearance only. JST VH side-entry family drawing and footprint plan.
# Local +Y in KiCad is -Y in STEP. Latch and mating plug are not detailed.
for count in [2,3]:
    model=STEPControl_Writer()
    width=3.96*(count-1)+3.90
    box(-1.95,-5.7,0,width,7.70,8.5)
    box(-.9,-11.9,0,width-2.1,6.2,8.5)
    for i in range(count):
        x=i*3.96
        box(x-.5,-.5,-3.1,1,1,3.1)
        box(x-.5,-13.4,3,1,1.5,1)
    assert model.Write(str(dest/f"S{count}P-VH.step"))==IFSelect_RetDone

for name in ("IRF4905","C315","453","S2P-VH","S3P-VH"):
    path=dest/(name+".step")
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")
