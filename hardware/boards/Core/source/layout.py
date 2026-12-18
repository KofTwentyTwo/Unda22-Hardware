"""Run from the board folder with KiCad 9 pcbnew and the standard footprints."""
import os
from design import *
import pcbnew as p
# Fixed, board-specific seed keeps generated KiCad item IDs stable.
p.KIID.SeedGenerator(220101)
b=p.BOARD()
b.GetDesignSettings().SetAuxOrigin(p.VECTOR2I(p.FromMM(100),p.FromMM(65)))
tb=p.TITLE_BLOCK()
tb.SetTitle("Unda22 Core headphone driver")
tb.SetRevision("A1")
tb.SetCompany("Unda22")
b.SetTitleBlock(tb)
mm=p.FromMM
def at(x,y): return p.VECTOR2I(mm(x+100),mm(y+65))
def dim(d):return p.VECTOR2I(mm(d),mm(d))
NET={}
for name in sorted({n for part in parts.values() for n in part.nets}):
    n=p.NETINFO_ITEM(b,'/'+name)
    b.Add(n)
    NET[name]=n
pads={}
for r,c in parts.items():
    lib,item=c.footprint.split(':')
    base=root if lib=="Core" else Path(os.environ["KICAD9_FOOTPRINT_DIR"])
    fp=p.FootprintLoad(str(base/(lib+".pretty")),item)
    assert fp,r
    fp.SetFPID(p.LIB_ID(lib,item))
    if r in ('C1','C3','C4','C5','C6','C7'):
        partname={'C1':'EEUFR1E221','C4':'MKS2-2u2','C5':'MKS2-2u2'}.get(r,'EEUFR1C102')
        fp.Models()[0].m_Filename='${KIPRJMOD}/models/'+partname+'.step'
    if r=='J6':fp.Models().clear()
    fp.SetReference(r)
    fp.SetValue(c.value)
    path=p.KIID_PATH()
    for u in [sheet,uid(r)]:path.push_back(p.KIID(u))
    fp.SetPath(path)
    fp.SetPosition(at(*c.xy))
    fp.SetOrientationDegrees(c.rot)
    b.Add(fp)
    fld=fp.Reference()
    fld.SetVisible(bool(c.label))
    if c.label:
        fld.SetTextSize(dim(1))
        fld.SetTextThickness(mm(.15))
        fld.SetTextAngleDegrees(-c.rot)
        fld.SetPosition(at(*c.label))
    fp.Value().SetVisible(False)
    for pad in fp.Pads():
        no=pad.GetNumber()
        if no:
            net=c.nets[int(no)-1]
            pad.SetNet(NET[net])
            x,y=p.ToMM(pad.GetPosition())
            pads[r+"."+no]=(net,(round(x-100,5),round(y-65,5)))
def line(a,z,layer=p.Edge_Cuts,width=.1):
    s=p.PCB_SHAPE(b)
    s.SetShape(p.SHAPE_T_SEGMENT)
    s.SetStart(at(*a)); s.SetEnd(at(*z))
    s.SetLayer(layer); s.SetWidth(mm(width)); b.Add(s)
points=[(0,0),(80,0),(80,70),(0,70),(0,0)]
for aa,zz in zip(points,points[1:]):line(aa,zz)
def silk(x,y,s,h=1):
    h=max(h,1.0)
    t=p.PCB_TEXT(b)
    t.SetText(s);t.SetLayer(p.F_SilkS);t.SetPosition(at(x,y))
    t.SetTextSize(dim(h));t.SetTextThickness(mm(.16))
    b.Add(t)
def track(net,*pts,w=.36,back=False):
    p0=None
    for t in pts:
        if isinstance(t,str):
            n,t=pads[t]
            assert n==net,(n,net,t)
        if p0 is not None and p0!=t:
            s=p.PCB_TRACK(b);s.SetLayer(p.B_Cu if back else p.F_Cu)
            s.SetStart(at(*p0));s.SetEnd(at(*t));s.SetNet(NET[net])
            s.SetWidth(mm(w));b.Add(s)
        p0=t
def via(net,xy):
    v=p.PCB_VIA(b)
    v.SetNet(NET[net]);v.SetPosition(at(*xy))
    v.SetWidth(mm(.85));v.SetDrill(mm(.40));v.SetLayerPair(p.F_Cu,p.B_Cu)
    b.Add(v)
def ground(ref,xy):
    via("GND",xy)
    track("GND",ref,xy,w=.55)
track("VIN","J1.1","D1.2",w=.85)
track("VCC","D1.1",(14,15),"C1.1",w=.85)
track("VCC","D1.1",(11,17),(11,23),"R1.1",w=.72)
track("VCC",(11,23),"TP1.1",(11,38),(15.5,42.5),(23.5,42.5),w=.72)
via("VCC",(23.5,42.5));via("VCC",(33.05,42.5))
track("VCC",(23.5,42.5),(33.05,42.5),w=.8,back=True)
track("VCC",(33.05,42.5),"C2.1",(33.05,37.405),(34.55,35.905),"U1.8",w=.55)
track("VCC",(33.05,42.5),(34.5,42.5),(38,46),"D2.1",(38,50.46),"K1.1",w=.62)
ground("C2.2",(36.3,38));ground("U1.4",(40.65,32.095))
track("BIAS","R1.2",(18,23),"R2.1",w=.48)
track("BIAS","TP3.1",(24.7,28.3),(23,30),w=.48)
track("BIAS",(18,23),(18,25),(21,28),"C3.1",(23,30),"R5.1",w=.48)
ground("R2.2",(24.3,23))
for x,ref in [(32.5375,"R5.1"),(47.4625,"R6.1")]:
    via("BIAS",(x,28.25))
    track("BIAS",ref,(x,28.25))
track("BIAS",(32.5375,28.25),(47.4625,28.25),back=True)
track("LINE_L","J2.1",(37.5,3.8),(38.8,2.5),"R13.1")
track("LINE_R","J2.3",(45,7.5),"R14.1")
track("FIX_L","R13.2",(55,2.5),"J3.1")
track("FIX_R","R14.2",(53.46,9.4975),(59.5,9.4975),(62.5,6.4975),"J3.3")
for i,(ch,x) in enumerate([("L",1),("R",-1)]):
    def m(t,y):return (40-x*t,y)
    track("LINE_"+ch,"J2."+str(1+i*2),m(2.5,7),m(6.25,10.75),"J4."+str(1+5*i))
    track("WIP_"+ch,"J4."+str(2+3*i),m(3.75,18.3),m(5.25,19.8),"R"+str(3+i)+".1")
    track("ATT_"+ch,"R"+str(3+i)+".2",m(11,22.2625),"C"+str(4+i)+".1")
    track("IN_"+ch,"C"+str(4+i)+".2",m(6,26.5),m(4.5375,27.9625),"R"+str(5+i)+".2",m(4.5375,31.0325+1.27*i),m(3.475,32.095+1.27*i),"U1."+str(5-i*2),w=.32)
    track("DRV_"+ch,"U1."+str(6-i*4),"U1."+str(7-i*6),"R"+str(7+i)+".1",w=.40)
    track("CAP_"+ch,"R"+str(7+i)+".2",m(13,36.1725+1.27*i),"C"+str(6+i)+".1",w=.58)
    track("AC_"+ch,"C"+str(6+i)+".2",m(13,52.08),m(9,56.08),"K1."+str(3+3*i),w=.58)
    track("NC_"+ch,"R"+str(9+i)+".1","K1."+str(2+5*i),w=.46)
    ground("R"+str(9+i)+".2",m(9.4625,51.7))
    track("PH_"+ch,"K1."+str(4+i),m(3.42,59.5),"R"+str(15+i)+".1",w=.56)
    track("PH_"+ch,m(3.42,59.5),m(4.2,60.28),"J6."+str(1+2*i),w=.56)
    ground("R"+str(15+i)+".2",m(11.2,59.5))
track("COIL","K1.8",(42.54,49),(42,48.46),"D2.2",(44.2625,46),"Q1.3",w=.48)
ground("Q1.2",(48.80,46.05))
track("EN","J5.1","R11.1")
track("BASE","R11.2",(60.5375,49),(58.5,49),"R12.1")
track("BASE",(58.5,49),(56,49))
via("BASE",(56,49));via("BASE",(48.80,47.95))
track("BASE",(56,49),(54.95,47.95),(48.80,47.95),back=True)
track("BASE",(48.80,47.95),"Q1.1")
ground("R12.2",(58.5,55.8))
for args in [(14.0,1.25,"+12   G",.82),(40,1.25,"L   G   R",.82),(60,1.25,"L   G   R",.82),(40,10.35,"SOURCE",1),(64.5,12,"FIXED",1),(33.75,20.8,"L",.8),(36.25,20.8,"Lw",.8),(38.75,20.8,"G",.8),(41.25,20.8,"G",.8),(43.75,20.8,"Rw",.8),(46.25,20.8,"R",.8),(72.5,49,"EN",.86),(72.5,51.54,"G",.86),(40,67.25,"TIP     S     RING",.88),(14,52,"UNDA22",2.30),(14,55.8,"CORE  /  A1",1.45),(14,59,"BENCH-01",.98),(64,61,"3V3 ENABLE",1),(64,63.6,"WAIT 5 s",1),(64,66.2,"DUMMY LOAD",.95),(19,42.8,"BIAS",.9),(40,24.9,"LEVEL",.94)]:
    silk(*args)
for y in (48.8,61.6):line((5,y),(23,y),p.F_SilkS,.22)
z=p.ZONE(b)
z.SetLayer(p.B_Cu);z.SetNet(NET["GND"]);z.SetLocalClearance(mm(.32))
z.SetMinThickness(mm(.25));z.SetPadConnection(p.ZONE_CONNECTION_THT_THERMAL)
z.SetThermalReliefGap(mm(.35));z.SetThermalReliefSpokeWidth(mm(.45))
poly=z.Outline();poly.NewOutline()
# Set the rear return back from all four fastener envelopes.
for xy in [(1,8),(8,8),(8,1),(72,1),(72,8),(79,8),(79,62),(72,62),(72,69),(8,69),(8,62),(1,62)]:
    poly.Append(at(*xy))
b.Add(z)
assert p.SaveBoard(str(root/(title+".kicad_pcb")),b,True)  # Leave the project rules intact.
# KiCad 9 does not expose BOARD_STACKUP setters via pcbnew.
# Insert the design stack before the reload and refill so the job comes from KiCad.
board_file=root/(title+".kicad_pcb")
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
b=p.LoadBoard(str(root/(title+".kicad_pcb")))
b.BuildConnectivity()
p.ZONE_FILLER(b).Fill(b.Zones())
assert p.SaveBoard(str(root/(title+".kicad_pcb")),b,True)  # Leave the project rules intact.
libraries=[]
for lib in sorted({c.footprint.split(':')[0] for c in parts.values()}):
    folder="${KIPRJMOD}" if lib=="Core" else "${KICAD9_FOOTPRINT_DIR}"
    libraries.append(f' (lib (name "{lib}")(type "KiCad")(uri "{folder}/{lib}.pretty")(options "")(descr ""))')
(root/"fp-lib-table").write_text("\n".join(["(fp_lib_table"," (version 7)",*libraries,")",""]))
bom()
