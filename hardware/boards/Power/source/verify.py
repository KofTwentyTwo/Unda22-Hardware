"""Audit the actual netlist and exports. Extract positive trace DC resistance for ngspice."""
from parts import *
import os,re,subprocess,xml.etree.ElementTree as ET
import pcbnew as pcb
from xml.sax.saxutils import escape
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
check=BASE/"checks"
fab=BASE/"fabrication"
audit=[]
def log(s):
    audit.append(s)
    print(s)
# Strip host paths only, without changing KiCad's pin/net data.
netlist=check/"Power.xml"
symbols=escape(os.environ["KICAD9_SYMBOL_DIR"].rstrip("/"))
netlist.write_text(netlist.read_text().replace(escape(str(BASE))+'/', '')
                   .replace(symbols+'/', '${KICAD9_SYMBOL_DIR}/'))
xml=ET.parse(netlist)
for comp in xml.findall("components/comp"):
    ref=comp.get("ref")
    assert comp.findtext("footprint")==parts[ref][2],ref
    if parts[ref][5]:
        assert comp.findtext("fields/field[@name='MPN']")==parts[ref][5],ref
fitted={ref for ref,data in parts.items() if data[5]}
step=check/"Power-A1.step"
# KiCad / Open CASCADE add incidental trailing spaces to ASCII drawings.
def trim(path):
    path.write_text(re.sub(r"[ \t]+$", "", path.read_text(), flags=re.M))

trim(step)
trim(check/"Assembly.svg")
models=re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+','([A-Z]+\d+)'",step.read_text())
assert sorted(fitted)==sorted(models),fitted.symmetric_difference(models)
reader=STEPControl_Reader()
assert reader.ReadFile(str(step))==IFSelect_RetDone and reader.TransferRoots()>0
bb=Bnd_Box()
BRepBndLib.AddOptimal_s(reader.OneShape(),bb,False,False)
x0,y0,z0,x1,y1,z1=[round(v,3) for corner in (bb.CornerMin(),bb.CornerMax()) for v in corner.Coord()]
assert (x0,y0,x1,y1)==(0,-62,152,0) and z0>=-2 and 22.5 < z1 <= 1.6+22
log(f"PASS   {len(fitted)} fitted references in STEP. Envelope X {x0} to {x1}, Y {y0} to {y1}, Z {z0} to {z1} mm.")
log("STEP omits mated harnesses and fasteners. Q1, VH, fuses and C2 use clearance models.")
mapping={}
for n in xml.findall("./nets/net"):
    for node in n:
        mapping[(node.get("ref"),int(node.get("pin")))]=n.get("name").lstrip("/")
for ref,data in parts.items():
    for i,name in enumerate(data[3],1):
        assert mapping[ref,i]==(name or "unconnected-(J1-Pin_2-Pad2)")
assert mapping["J1",1]=="VIN" and mapping["J1",3]=="GND"
assert mapping["Q1",2]=="FUSED" and mapping["Q1",3]=="BUS_12V"
assert len({mapping["J"+str(i),1] for i in range(2,8)})==6
for i,x,load,ma,amps,code in branches:
    assert mapping[f"J{i}",1]==mapping[f"F{i}",2]==load
    assert mapping[f"J{i}",2]=="GND" and mapping[f"F{i}",1]=="BUS_12V"
    assert (ma+3)<750*float(amps)
log(f"PASS   {len(mapping)} pins checked. Six separate output nets each pass through a branch fuse.")
assert len(list(fab.glob("*.gbr")))==7
for f in fab.glob("*.gbr"):
    assert f.read_text().rstrip().endswith("M02*")
assert (fab/(NAME+"-F_Paste.gbr")).read_text().count("D03*")==30
assert "G36*" in (fab/(NAME+"-B_Cu.gbr")).read_text()
edges=(fab/(NAME+"-Edge_Cuts.gbr")).read_text()
assert set(re.findall(r'X(\d+)Y(-\d+)D0[12]',edges))=={(str(x*10**6),str(y*10**6)) for x in (70,222) for y in (-70,-132)}
for kind,count in [("PTH",39),("NPTH",4)]:
    f=(fab/(NAME+"-"+kind+".drl")).read_text()
    holes=re.findall(r"^X([.0-9]+)Y(-[.0-9]+)",f,re.M)
    assert len(holes)==count and f.rstrip().endswith("M30")
    if kind=="NPTH":
        assert "T1C3.200" in f and {(float(x)-70,-float(y)-70) for x,y in holes}=={(x,y) for x in [5,147] for y in [5,57]}
log("PASS   Gerber profile 152 x 62 mm, 7 complete layers, 30 paste flashes, return pour, 39 plated drills and 4 M3 holes.")
b=pcb.LoadBoard(str(BASE/(NAME+".kicad_pcb")))
# Snap to a 10 nm grid to avoid a 1 nm KiCad conversion rounding discrepancy at Q1.
def pt(v): return (round(v.x,-1),round(v.y,-1))
def pin(ref,num): return pt(b.FindFootprintByReference(ref).FindPadByNumber(str(num)).GetPosition())
def node(c): return "n%d_%d"%c
traces=[]
for tr in b.GetTracks():
    if isinstance(tr,pcb.PCB_VIA):continue
    net=tr.GetNetname().lstrip("/")
    if net not in ["VIN","FUSED",B]+[a[2] for a in branches]: continue
    # Geometrical squares. Top copper, 35 um at 70 C, no pad spreading correction.
    rsq=1.724e-8*(1+.00393*50)/35e-6
    ohms=rsq*tr.GetLength()/tr.GetWidth()
    traces.append((pt(tr.GetStart()),pt(tr.GetEnd()),ohms,net))
assert all(w>=0.000001 for _,_,w,_ in traces)
loads=sum(entry[3] for entry in branches)/1000
assert abs(loads-3.50)<1e-6
log(f"PASS   {len(traces)} positive copper segments extracted at 35 um and 70 C. Total external DC load {loads:.3f} A.")
log("DC estimates at PCB pads only. 2 milliohm lumped common return, cold fuse R x 1.5, 40 milliohm Q1, 2.0 V LED approximation.")
log("J1_V   Iin_A   Q1_W   TP1_V   Core_V    VU_V    Spectrum_V   Scope_V   Player_V    Amp_V")
src=["Unda22 distribution, full-load DC sensitivity at J1 pads",f"Vs {node(pin('J1',1))} 0 12","Rreturn g 0 0.002"]
for i,(start,end,ohms,net) in enumerate(sorted(traces)):
    src.append(f"Rw{i} {node(start)} {node(end)} {ohms:.10g}")
def across(name,ref,a,b,v):
    src.append(f"{name} {node(pin(ref,a))} {node(pin(ref,b))} {v}")
across("RF1","F1",1,2,.0125*1.5)
across("RQ1","Q1",2,3,.040)
src+=[f"Rbleed {node(pin('R8',1))} g 10000","Vled vled g 2.0"]
for i,x,load,ma,amps,code in branches:
    across("RF"+str(i),"F"+str(i),1,2,{1:.078,1.5:.063,2.5:.0286}[float(amps)]*1.5)
    src+=[f"I{i} {node(pin('J'+str(i),1))} g {ma}m",f"Rled{i} {node(pin('R'+str(i),1))} vled 4700"]
src+=[".control","set wr_vecnames","set wr_singlescale","dc Vs 11.4 12.6 0.6","let supply=-i(Vs)","let pq=supply*supply*0.04"]
for i in range(1,8):
    ptname="TP1" if i==1 else f"J{i}"
    src.append(f"let j{i} = v({node(pin(ptname,1))}) - v(g)")
src+=["wrdata sweep.txt supply pq j1 j2 j3 j4 j5 j6 j7","quit",".endc",".end"]
(check/"distribution.cir").write_text("\n".join(src)+"\n")
proc=subprocess.run(["ngspice","-n","-b","distribution.cir"],cwd=check,env={**os.environ,"SPICE_SCRIPTS":str(BASE/"source")},text=True,capture_output=True,check=True)
assert "error" not in proc.stderr.lower(),proc.stderr
trim(check/"sweep.txt")
rows=(check/"sweep.txt").read_text().splitlines()[1:]
assert len(rows)==3
for row in rows:
    vals=[float(a) for a in row.split()]
    vin,amps,pq,*outputs=vals
    assert 3.5<amps<3.55 and pq<.55 and min(outputs)>vin-.40
    log("  ".join(f"{v:7.4f}" for v in vals))
log("PASS   Calculated voltage drop below 400 mV, Q1 below 550 mW, input below 3.55 A for all three modeled operating points.")
log("The model uses a conducting resistance for Q1. It does not test reverse polarity, startup, hot plugging, fuse clearing, stability or thermal safety.")
(check/"verification.txt").write_text("\n".join(audit)+"\n")

# Check actual plotted line apertures, including polarity marks from library graphics.
silk, = fab.glob("*-F_Silkscreen.*")
widths = [float(x) for x in re.findall(r"^%ADD[0-9]+C,([.0-9]+)\*%",silk.read_text(),re.M)]
assert min(widths) >= .15, widths
