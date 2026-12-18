"""Regenerate with KiCad 9 pcbnew and the official footprint libraries."""
import os,csv
from pathlib import Path
import pcbnew as p
from parts import *
mm=p.FromMM
def pos(x,y):
    return p.VECTOR2I(mm(70+x),mm(70+y))
def xy(v):
    return round(p.ToMM(v.x)-70,5),round(p.ToMM(v.y)-70,5)
# Fixed, board-specific seed keeps generated KiCad item IDs stable.
p.KIID.SeedGenerator(220201)
b=p.BOARD()
b.SetCopperLayerCount(2)
d=b.GetDesignSettings()
d.SetAuxOrigin(pos(0,0))
d.SetGridOrigin(pos(0,0))
d.SetBoardThickness(mm(1.6))
tb=b.GetTitleBlock()
tb.SetTitle("Unda22   /   Power")
tb.SetRevision("A1")
tb.SetDate("2026-12-17")
b.SetTitleBlock(tb)
nets={}
for data in parts.values():
    for name in data[3]:
        if name not in nets:
            n=p.NETINFO_ITEM(b,"/"+name if name else "unconnected-(J1-Pin_2-Pad2)")
            b.Add(n)
            nets[name]=n
positions=[]
def place(ref,x,y,a,rx,ry):
    sym,val,fp,names,mfr,mpn,source=parts[ref]
    lib,name=fp.split(":")
    directory=BASE/"Power.pretty" if lib in ("Power","Connector_Power") else Path(os.environ["KICAD9_FOOTPRINT_DIR"])/(lib+".pretty")
    f=p.FootprintLoad(str(directory),name)
    if not f: raise ValueError(fp)
    f.SetFPID(p.LIB_ID(lib,name))
    f.SetPath(p.KIID_PATH("/"+uid(ref)))
    if ref.startswith("F") or ref in ("J1","J7"):
        model="453" if ref.startswith("F") else val
        f.Models()[0].m_Filename="${KIPRJMOD}/models/"+model+".step"
    f.SetReference(ref)
    f.SetValue(val)
    f.SetPosition(pos(x,y))
    f.SetOrientationDegrees(a)
    t=f.Reference()
    if rx is None: t.SetVisible(False)
    else:
        t.SetTextAngleDegrees(0)
        t.SetTextSize(p.VECTOR2I(mm(1.0),mm(1.0)))
        t.SetTextThickness(mm(.15))
        t.SetPosition(pos(rx,ry))
    b.Add(f)
    for pad in f.Pads():
        if pad.GetNumber():
            pad.SetNet(nets[names[int(pad.GetNumber())-1]])
    positions.append((ref,val,mpn,fp,x,y,a,"top","bare" if not mpn else "smt" if ref[0] in "FR" else "manual"))
    return f
def pin(ref,i):
    return xy(b.FindFootprintByReference(ref).FindPadByNumber(str(i)).GetPosition())
def trace(net,w,*points):
    for a,z in zip(points,points[1:]):
        if a==z: continue
        t=p.PCB_TRACK(b)
        t.SetNet(nets[net])
        t.SetWidth(mm(w))
        t.SetLayer(p.F_Cu)
        t.SetStart(pos(*a))
        t.SetEnd(pos(*z))
        b.Add(t)
def line(a,z,w=.18,layer=p.F_SilkS):
    l=p.PCB_SHAPE(b)
    l.SetShape(p.SHAPE_T_SEGMENT)
    l.SetLayer(layer)
    l.SetStart(pos(*a))
    l.SetEnd(pos(*z))
    l.SetWidth(mm(w))
    b.Add(l)
def text(s,x,y,h=1.15,w=.18):
    t=p.PCB_TEXT(b)
    h,w=max(h,1.0),max(w,.15)
    t.SetText(s)
    t.SetLayer(p.F_SilkS)
    t.SetPosition(pos(x,y))
    t.SetTextSize(p.VECTOR2I(mm(h),mm(h)))
    t.SetTextThickness(mm(w))
    b.Add(t)
outline=[(0,0),(152,0),(152,62),(0,62),(0,0)]
for q,r in zip(outline,outline[1:]): line(q,r,.05,p.Edge_Cuts)
for i,(x,y) in enumerate([(5,5),(147,5),(147,57),(5,57)],1): place(f"H{i}",x,y,0,None,None)
place("J1",21,14.6,180,9.3,13.3)
place("F1",21,24.5,-90,16.3,23.4)
place("Q1",18.46,36,0,20.9,40.0)
place("R1",11,36,180,11,33.7)
place("D1",23.54,44,180,18.5,47.1)
place("C1",36,45,0,38.5,52)
place("C2",47,43,0,48.25,46.1)
place("TP1",55,45,0,55,42.4)
place("TP2",65,45,0,65,42.4)
place("R8",60,45,0,60,47.6)
text("12V IN",17.04,19,1.4,.21)
text("5A",16.3,25.5,1)
text("-   NC   +",17.04,17.1,.86,.14)
text("BUS",55,47.6,1)
text("GND",65,47.6,1)
trace("VIN",2.95,pin("J1",1),pin("F1",1))
trace("FUSED",2.95,pin("F1",2),(21,32))
trace("FUSED",2.04,(21,32),pin("Q1",2))
trace("GATE",.5,pin("R1",1),pin("Q1",1))
trace("GATE",.5,pin("R1",1),(13.38,36.9175),pin("D1",2))
v=p.PCB_VIA(b)
v.SetPosition(pos(8,36))
v.SetWidth(mm(1.2))
v.SetDrill(mm(.6))
v.SetNet(nets[G])
b.Add(v)
trace(G,.5,pin("R1",2),(8,36))
trace(B,2.04,pin("Q1",3),(27,36))
trace(B,4,(27,36),(36,36),(40,36))
trace(B,3,(40,36),*[(x,36) for x in [47,55,60,79,98,117,136]])
trace(B,.6,pin("Q1",3),pin("D1",1))
trace(B,2.3,(36,36),pin("C1",1))
trace(B,1.1,(47,36),pin("C2",1))
trace(B,.9,(55,36),pin("TP1",1),pin("R8",1))
trace(G,.75,pin("R8",2),pin("TP2",1))
for i,x,load,ma,amps,code in branches:
    j,f,r,led=[a+str(i) for a in "JFRD"]
    high=i==7
    place(j,x,14.6 if high else 10.4,180,x-7.5,12.5 if high else 10.5)
    place(f,x,24.5,90,x-4.5,23.5)
    place(r,x+6,22.045,0,x+6,19.8)
    place(led,x+10.0025,27.4,180,x+8.73,31.3)
    text(amps+"A",x-4.5,25.5,.9,.14)
    text(load,x-1,19 if high else 16.5,1.35,.22)
    text("-    +",x-(1.98 if high else 1.25),17.1 if high else 13.75,.95,.15)
    if not high: text(f"{ma} mA",x-1,19,.88,.14)
    if high: text("1.6 A",x-4.5,29,.9,.14)
    width=2.5 if high else 1.35
    trace(B,width,(x,36),pin(f,1))
    trace(load,width,pin(f,2),pin(j,1))
    trace(load,.5,pin(f,2),pin(r,1))
    trace(f"LED{i}",.5,pin(r,2),pin(led,2))
    line((x-8,20.5),(x-8,32),.15)
line((28,2),(28,30),.23)
line((11,54),(141,54),.23)
text("12 V DC    /    3.5 A TOTAL LOAD    /    ISOLATED SUPPLY ONLY",76,57.75,1.33,.22)
text("UNDA22",96,45.4,3.5,.58)
text("POWER    /    A1",128,45.45,2,.33)
text("BENCH-01",128,41.25,1.15,.18)
text("SIX FUSED OUTPUTS     +     COMMON RETURN",110,50.3,1.05,.17)
wave=[(70,45.5),(72,45.5),(73,42.5),(75,48.5),(76,45.5),(78,45.5)]
for x,y in zip(wave,wave[1:]): line(x,y,.52)
# A single continuous return on the rear face, with clearance around fasteners.
z=p.ZONE(b)
z.SetLayer(p.B_Cu)
z.SetNet(nets[G])
z.SetLocalClearance(mm(.35))
z.SetMinThickness(mm(.25))
z.SetPadConnection(p.ZONE_CONNECTION_FULL)
o=z.Outline()
o.NewOutline()
for x,y in [(1,10),(10,10),(10,1),(142,1),(142,10),(151,10),(151,52),(142,52),(142,61),(10,61),(10,52),(1,52)]:
    pt=pos(x,y)
    o.Append(pt.x,pt.y)
b.Add(z)
assert len(positions)==len(parts)
assert p.SaveBoard(str(BASE/(NAME+".kicad_pcb")),b,True)  # Leave the project rules intact.
# KiCad 9 does not expose BOARD_STACKUP setters via pcbnew.
# Insert the design stack before the reload and refill so the job comes from KiCad.
board_file=BASE/(NAME+".kicad_pcb")
data=board_file.read_text()
assert data.count("(setup\n")==1
stack="""(stackup
        (layer "F.SilkS" (type "Top Silk Screen") (color "White"))
        (layer "F.Paste" (type "Top Solder Paste"))
        (layer "F.Mask" (type "Top Solder Mask") (color "Green") (thickness 0.01))
        (layer "F.Cu" (type "copper") (thickness 0.035))
        (layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
        (layer "B.Cu" (type "copper") (thickness 0.035))
        (layer "B.Mask" (type "Bottom Solder Mask") (color "Green") (thickness 0.01))
        (layer "B.Paste" (type "Bottom Solder Paste"))
        (layer "B.SilkS" (type "Bottom Silk Screen"))
        (copper_finish "ENIG") (dielectric_constraints no))"""
board_file.write_text(data.replace("(setup\n","(setup\n"+stack+"\n"))
b=p.LoadBoard(str(BASE/(NAME+".kicad_pcb")))
b.BuildConnectivity()
p.ZONE_FILLER(b).Fill(b.Zones())
assert p.SaveBoard(str(BASE/(NAME+".kicad_pcb")),b,True)  # Leave the project rules intact.
with (BASE/"Placement.csv").open("w",newline="") as stream:
    w=csv.writer(stream,lineterminator="\n")
    w.writerow(["Reference","Value","Part number","Footprint","Origin X mm right","Origin Y mm forward","Angle degrees CCW","Side","Assembly"])
    w.writerows(positions)
bom()
