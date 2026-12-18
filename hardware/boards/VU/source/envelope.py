"""Conservative VU B fit exchange. Rear left is (0,0,0) on the board underside."""
from itertools import combinations
from pathlib import Path

from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.Bnd import Bnd_Box
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.IFSelect import IFSelect_RetDone
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_ColorGen, XCAFDoc_DocumentTool
from design import parts

def require(ok, message):
    if not ok:
        raise ValueError(message)

def box(x, y, z, width, depth, height):
    return BRepPrimAPI_MakeBox(gp_Pnt(x-width/2,-y-depth/2,z),width,depth,height).Shape()

def cylinder(x, y, z, radius, height):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,-y,z), gp_Dir(0,0,1)), radius, height).Shape()

doc=TDocStd_Document(TCollection_ExtendedString('XmlXCAF'))
shapes=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
colors=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())

def add(shape, name, color):
    label=shapes.AddShape(shape,False)
    TDataStd_Name.Set_s(label,TCollection_ExtendedString(name))
    colors.SetColor(label, Quantity_Color(*color,Quantity_TOC_RGB), XCAFDoc_ColorGen)

pcb=box(46,49.5,0,92,99,1.6)
for bucket in ('H1','H2','H3','H4'):
    hole=parts[bucket]['pads'][0]
    pcb=BRepAlgoAPI_Cut(pcb,cylinder(hole['x'],hole['y'],-.1,hole['hole']/2,1.8)).Shape()
add(pcb,'VU B - mounting holes only',(.02,.17,.095))
bodies=[]
for ref,p in parts.items():
    kind=p['kind']
    if p['assembly']!='fit':
        continue
    x,y,w,d,h=(p[k] for k in ['x','y','w','d','h'])
    if kind=='SOIC14':
        w=6.20  # Include leads. Retain body envelope in placement.csv.
    tint={'XH2':(.81,.79,.68),'C_Film_5':(.53,.035,.03),'C_0805':(.54,.31,.15),
          '3296W':(.025,.19,.47),'SOIC14':(.012,.014,.018)}.get(kind,(.06,.07,.08))
    solid=cylinder(x,y,1.6,w/2,h) if kind.startswith('C_Radial') else box(x,y,1.6,w,d,h)
    add(solid,ref+' '+p['mpn'],tint)
    bodies.append((ref,x,y,w,d))
for (a,x,y,w,d),(b,u,v,s,t) in combinations(bodies,2):
    require(abs(x-u)>=(w+s)/2 or abs(y-v)>=(d+t)/2,'Intersecting reserved bodies '+a+' '+b)
path=Path('checks/Unda22-VU-envelope.step')
out=STEPCAFControl_Writer()
out.SetNameMode(True)
out.SetColorMode(True)
require(out.Transfer(doc,STEPControl_AsIs) and out.Write(str(path))==IFSelect_RetDone,'STEP write')
path.write_bytes(b"\n".join(line.rstrip() for line in path.read_bytes().splitlines())+b"\n")
reader=STEPControl_Reader()
require(reader.ReadFile(str(path))==IFSelect_RetDone and reader.TransferRoots()>0, 'STEP import')
bounds=Bnd_Box()
BRepBndLib.AddOptimal_s(reader.OneShape(),bounds,False,False)
lo,hi=bounds.CornerMin(),bounds.CornerMax()
actual=(lo.X(),lo.Y(),lo.Z(),hi.X(),hi.Y(),hi.Z())
require(all(abs(a-b)<.002 for a,b in zip(actual,(0,-99,0,92,0,16.6))),f'STEP extents {actual}')
Path('checks/fit.txt').write_text(
    f'VU B. Reimported 92 x 99 x 16.6 mm including PCB, mm tolerance 0.002.\n'
    f'{len(bodies)} fitted body reserves, no pairwise XY box overlap. Four M3 cuts.\n'
    'Hold physical fit. Excludes wires, plugs, tails, solder joints, tolerances and movements.\n')
