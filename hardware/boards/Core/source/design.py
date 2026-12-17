"""Unda22 Core A | single source for KiCad symbols, pads and purchasing data."""
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from dataclasses import dataclass
from collections import defaultdict
import csv
root = Path(__file__).resolve().parents[1]
title = "Core-A"
def uid(key):
    return str(uuid5(NAMESPACE_URL,"unda22:core:revA:"+key))
sheet = uid("sheet")
@dataclass
class Part:
    ref:str
    value:str
    model:str
    footprint:str
    nets:list
    xy:tuple
    rot:int
    label:tuple
    symbol:str
    spec:str
parts={}
def add(ref, val, model, fp, nets, xy, rot, label, sym, spec):
    parts[ref]=Part(ref,val,model,fp,nets.split(),xy,rot,label,sym,spec)
def xh(ref, val, nets, xy, label):
    n=len(nets.split())
    add(ref,val,f"JST B{n}B-XH-A(LF)(SN)",f"Connector_JST:JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical",nets,xy,0,label,f"XH{n}","Vertical, keyed, 2.50 mm pitch")
xh("J1","12 V","VIN GND",(13,5),(9.5,10))
xh("J2","SOURCE","LINE_L GND LINE_R",(37.5,5),(32,5))
xh("J3","FIXED","FIX_L GND FIX_R",(57.5,5),(68,5))
parts["J3"].symbol="Tap3"
xh("J4","LEVEL","LINE_L WIP_L GND GND WIP_R LINE_R",(33.75,16),(27.5,16))
add("J5","ENABLE","Samtec TSW-102-07-G-S","Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical","EN GND",(69,49),0,(69,46),"Header2","0 / 3.3 V active high, common ground")
add("J6","PHONES","Board pads","Connector_Wire:SolderWire-0.25sqmm_1x03_P4.2mm_D0.65mm_OD1.7mm","PH_L GND PH_R",(35.8,64),0,(31.5,64),"Wire3","Three soldered conductors to panel jack")
for r,pos,rot,lab,nets in [('D1',(13,13),90,(9.5,13),"VCC VIN"),('D2',(40,46),0,(40,43),"VCC COIL")]:
    add(r,"SS14","Vishay SS14-E3/61T","Diode_SMD:D_SMA",nets,pos,rot,lab,"Schottky","1 A 40 V SMA, band at pin 1")
add("U1","OPA1688","TI OPA1688IDR","Package_SO:SOIC-8_3.9x4.9mm_P1.27mm","DRV_R DRV_R IN_R GND IN_L DRV_L DRV_L VCC",(40,34),180,(40,38.1),"OPA1688","SOIC-8 D, dual audio amplifier")
add("K1","G6K-2P","Omron G6K-2P DC12","Relay_THT:Relay_DPDT_Omron_G6K-2P","VCC NC_L AC_L PH_L PH_R AC_R NC_R COIL",(37.46,51),0,(40,49),"G6K_2P","12 V monostable, pin 1 positive, 2.54 mm pitch")
add("Q1","MMBT3904","onsemi MMBT3904LT1G","Package_TO_SOT_SMD:SOT-23","BASE GND COIL",(46.2,47),180,(46.2,44.3),"MMBT3904","SOT-23 NPN, B E C")
for i,xy,rot,lab,nets in [(1,(19,14),0,(20.75,8.3),"VCC GND"),(3,(21,32),180,(17.5,39),"BIAS GND"),(6,(27,40),-90,(21,38.7),"CAP_L AC_L"),(7,(53,40),-90,(57,36),"CAP_R AC_R")]:
    isbulk=i==1
    add(f"C{i}","220u" if isbulk else "1000u","Panasonic EEUFR1E221" if isbulk else "Panasonic EEUFR1C102","Capacitor_THT:CP_Radial_"+("D8.0mm_P3.50mm" if isbulk else "D10.0mm_P5.00mm"),nets,xy,rot,lab,"Polar","25 V 8 x 11.5 mm" if isbulk else "16 V 10 x 16 mm")
add("C2","100n","KEMET C0805C104K5RACTU","Capacitor_SMD:C_0805_2012Metric","VCC GND",(34,38),0,(34,40.4),"Cap","X7R 50 V 10%")
for i,ch,xy,rot,lab in [(4,"L",(29,25),0,(25.7,22.4)),(5,"R",(51,25),180,(54.3,22.4))]:
    add(f"C{i}","2u2","WIMA MKS2B042201F00JSSD","Capacitor_THT:C_Rect_L7.2mm_W5.0mm_P5.00mm",f"ATT_{ch} IN_{ch}",xy,rot,lab,"Cap","2.2 uF PET 50 V 5% P5 mm")
def resistor(i, value, nets, xy, rot, lab):
    add(f"R{i}",value,"Yageo RC1206FR-07"+value.upper()+"L","Resistor_SMD:R_1206_3216Metric",nets,xy,rot,lab,"Res","1206 thick film 1% 0.25 W")
resistor(1,"680R","VCC BIAS",(14,23),0,(14,20.7))
resistor(2,"680R","BIAS GND",(21,23),0,(21,20.7))
for i,ch,x,rot in [(0,"L",1,0),(1,"R",-1,180)]:
    def pos(offset,y):return (40-x*offset,y)
    resistor(3+i,"10K",f"WIP_{ch} ATT_{ch}",pos(12,19.8),180-rot,pos(12,17.7))
    resistor(5+i,"22K",f"BIAS IN_{ch}",pos(6,30),rot,pos(10.3,30))
    resistor(7+i,"4R7",f"DRV_{ch} CAP_{ch}",pos(10,34.635+i*1.27),180-rot,pos(10,32.45+i*1.27))
    resistor(9+i,"220R",f"NC_{ch} GND",pos(8,53.54),180-rot,pos(8,51.2))
    resistor(15+i,"470R",f"PH_{ch} GND",pos(9,59.5),180-rot,pos(9,61.6))
resistor(11,"2K2","EN BASE",(62,49),180,(62,46.7))
resistor(12,"100K","BASE GND",(58.5,52.5),-90,(62.3,52.5))
resistor(13,"100R","LINE_L FIX_L",(50,2.5),0,(50,4.8))
resistor(14,"100R","LINE_R FIX_R",(50,7.5),0,(50,9.8))
for i,xy in enumerate(((4,4),(76,4),(4,66),(76,66)),1):
    add(f"H{i}","M3","NPTH","MountingHole:MountingHole_3.2mm_M3","",xy,0,None,"Mount","3.2 mm non-plated")
def bom():
    groups=defaultdict(list)
    for p in parts.values():
        groups[(p.value,p.model,p.footprint,p.spec)].append(p.ref)
    with (root/"BOM.csv").open('w',newline='',encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(["Designators","Qty","Value / function","Manufacturer and part","KiCad footprint or location","Specification"])
        for (value,model,fp,spec),refs in groups.items():
            w.writerow([" ".join(refs),len(refs),value,model,fp,spec])
        w.writerows([["J7",1,"6.35 mm TRS","REAN NYS230","Front panel","Metal nut and washer supplied, wire to J6"],
            ["RV1",1,"Dual 10k audio taper","Alps Alpine RK09712200HA candidate","Front panel","Dual track, six wires to J4. Validate 300 degree travel and knob fit"],
            ["W1",1,"J1 mate","JST XHP-2","Harness","Power input"],
            ["W2 W3",2,"J2 and J3 mates","JST XHP-3","Harness","Mark source and fixed tap separately"],
            ["W4",1,"J4 mate","JST XHP-6","Harness","Dual volume"],
            ["W1-W4",14,"Crimp contacts","JST SXH-001T-P0.6","Harness","24 AWG, verify insulation diameter"],
            ["W5",1,"Enable socket","2.54 mm two-way female","Harness","Mark EN end"],
            ["W6",3,"Jack leads","24 AWG stranded","J6 to J7","Short and strain relieved"]])
if __name__=="__main__":bom()
