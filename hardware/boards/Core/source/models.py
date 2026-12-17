"""Generate nominal capacitor envelopes with cadquery-ocp-novtk 8.0.1.1.0."""
from pathlib import Path
from math import pi,cos,sin
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.gp import gp_Pnt,gp_Ax2,gp_Dir
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorGen
from OCP.Quantity import Quantity_Color,Quantity_TOC_RGB
from OCP.IFSelect import IFSelect_RetDone
dest=Path(__file__).resolve().parents[1]/"models"
dest.mkdir(exist_ok=True)
metal=(.54,.56,.56)
vinyl=(.013,.025,.024)
stripe=(.55,.57,.55)
dark=(.005,.005,.006)
def write(name,items):
    doc=TDocStd_Document(TCollection_ExtendedString("XmlXCAF"))
    shapes=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    cols=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    for shape,c in items:
        label=shapes.AddShape(shape,False)
        cols.SetColor(label,Quantity_Color(*c,Quantity_TOC_RGB),XCAFDoc_ColorGen)
    stp=STEPCAFControl_Writer()
    stp.SetColorMode(True)
    assert stp.Transfer(doc,STEPControl_AsIs)
    assert stp.Write(str(dest/(name+".step")))==IFSelect_RetDone
def cyl(x,z,r,h,theta=0,angle=2*pi):
    axis=gp_Ax2(gp_Pnt(x,0,z),gp_Dir(0,0,1),gp_Dir(cos(theta),sin(theta),0))
    return BRepPrimAPI_MakeCylinder(axis,r,h,angle).Shape()
def box(x,y,z,w,d,h):
    return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),w,d,h).Shape()
def leads(p,r):return [(cyl(xx,-3.2,r,3.2),metal) for xx in [0,p]]
for part,p,d,h in [('EEUFR1E221',3.5,8,11.5),('EEUFR1C102',5,10,16)]:
    x,r=p/2,d/2
    body=cyl(x,.3,r,h-.35)
    neg=cyl(x,.3,r,h-.35,-pi/12,pi/6)
    body=BRepAlgoAPI_Cut(body,neg).Shape()
    top=cyl(x,h-.05,r-.4,.05)
    for sx,sy in [(r*1.35,.11),(.11,r*1.35)]:
        top=BRepAlgoAPI_Cut(top,box(x-sx/2,-sy/2,h-.025,sx,sy,.1)).Shape()
    write(part,leads(p,.30)+[(body,vinyl),(neg,stripe),(top,metal),(cyl(x,0,r-.24,.30),dark)])
write('MKS2-2u2',leads(5,.25)+[(box(-1.1,-2.5,0,7.2,5,10),(.47,.012,.006))])
