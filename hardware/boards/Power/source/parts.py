"""Manufacturing and connection data shared by the board and schematic."""
import csv
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL

BASE = Path(__file__).resolve().parent.parent
NAME = "Unda22-Power"
def uid(name):
    return str(uuid5(NAMESPACE_URL,"urn:unda22:power:rev-a:"+name))
root = uid("sheet")
parts={}
VH = "https://www.jst-mfg.com/product/pdf/eng/eVH.pdf"
XH = "https://www.jst-mfg.com/product/pdf/eng/eXH.pdf"
LF = "https://www.littelfuse.com/assetdocs/fuse-451-and-453-datasheet?assetguid=533cd5cc-956c-4243-867f-6ab5a62f6ba1"
MOS = "https://www.infineon.com/assets/row/public/documents/24/49/infineon-irf4905-datasheet-en.pdf"
LED = "https://www.kingbrightusa.com/images/catalog/spec/wp710a10sgc.pdf"
ZENER = "https://www.onsemi.com/pdf/datasheet/1n4736at-d.pdf"
CP = "https://industrial.panasonic.com/ww/products/pt/aluminum-cap-lead/models/EEUFR1E471"
CC = "https://search.kemet.com/component-documentation/download/specsheet/C315C104K5R5TA"
RES = "https://www.vishay.com/docs/20035/dcrcwe3.pdf"
def part(ref,symbol,value,footprint,nets,manufacturer="",mpn="",doc=""):
    parts[ref]=(symbol,value,footprint,nets,manufacturer,mpn,doc)
def fuse(i,amps,code,nets):
    part(f"F{i}","Device:Fuse",amps+" A FF","Fuse:Fuse_Littelfuse-NANO2-451_453",nets,"Littelfuse","0453"+code+"MR",LF)
def resistor(i,value,code,nets):
    part(f"R{i}","Device:R",value,"Resistor_SMD:R_1206_3216Metric",nets,"Vishay","CRCW1206"+code+"FKEA",RES)
def vh(i,n,nets):
    part(f"J{i}",f"Connector_Generic:Conn_01x0{n}",f"S{n}P-VH",f"Connector_JST:JST_VH_S{n}P-VH_1x0{n}_P3.96mm_Horizontal",nets,"JST",f"S{n}P-VH(LF)(SN)",VH)
G="GND"
B="BUS_12V"
vh(1,3,("VIN",None,G))
fuse(1,"5","005.",("VIN","FUSED"))
part("Q1","Transistor_FET:Q_PMOS_GDS","IRF4905PbF","Package_TO_SOT_THT:TO-220-3_Vertical",("GATE","FUSED",B),"Infineon","IRF4905PbF",MOS)
resistor(1,"10k","10K0",("GATE",G))
part("D1","Device:D_Zener","1N4744A 15 V","Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal",(B,"GATE"),"onsemi","1N4744A",ZENER)
part("C1","Device:C_Polarized","470u 25 V","Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",(B,G),"Panasonic","EEU-FR1E471",CP)
part("C2","Device:C","100n 50 V","Capacitor_THT:C_Disc_D3.8mm_W2.6mm_P2.50mm",(B,G),"KEMET","C315C104K5R5TA",CC)
resistor(8,"10k","10K0",(B,G))
branches = [
    (2,60,"CORE",350,"1","001."),
    (3,79,"VU",200,"1","001."),
    (4,98,"SPECTRUM",350,"1","001."),
    (5,117,"SCOPE",350,"1","001."),
    (6,136,"PLAYER",650,"1.5","01.5"),
    (7,40,"AMP",1600,"2.5","02.5"),
]
for i,x,load,ma,amps,code in branches:
    if i==7: vh(7,2,(load,G))
    else: part(f"J{i}","Connector_Generic:Conn_01x02","S2B-XH-A","Connector_JST:JST_XH_S2B-XH-A_1x02_P2.50mm_Horizontal",(load,G),"JST","S2B-XH-A(LF)(SN)",XH)
    fuse(i,amps,code,(B,load))
    resistor(i,"4k7","4K70",(load,f"LED{i}"))
    part(f"D{i}","Device:LED","Green","LED_THT:LED_D3.0mm",(G,f"LED{i}"),"Kingbright","WP710A10SGC",LED)
for i,net in enumerate([B,G],1):
    part("TP"+str(i),"Connector:TestPoint",net,"TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm",(net,))
for i in range(1,5):
    part("H"+str(i),"Mechanical:MountingHole","M3","MountingHole:MountingHole_3.2mm_M3",())
def bom():
    groups={}
    for ref,(sym,val,fp,nets,mfr,mpn,source) in parts.items():
        groups.setdefault((val,mfr,mpn,fp,source),[]).append(ref)
    with (BASE/"BOM.csv").open("w",newline="",encoding="utf-8") as out:
        w=csv.writer(out)
        w.writerow(["Refs","Quantity","Value","Manufacturer","Part number","Footprint","Manufacturer link","Assembly"])
        for (val,mfr,mpn,fp,src),refs in groups.items():
            w.writerow([" ".join(sorted(refs)),len(refs),val,mfr,mpn,fp,src,"Fit" if mpn else "Bare board feature"])
        for ref,n,item,mpn,src in [("J1",1,"3-way input cable housing","VHR-3N",VH),("J7",1,"2-way amplifier cable housing","VHR-2N",VH),("J1 J7",4,"16 AWG contact","SVH-41T-P1.1",VH),("J2-J6",5,"2-way output housing","XHP-2",XH),("J2-J6",10,"22 AWG contact","SXH-001T-P0.6",XH)]:
            w.writerow([ref,n,item,"JST",mpn,"",src,"Harness board end only"])
if __name__=="__main__": bom()
